#!/usr/bin/env python3
"""
Generate image embeddings using OpenAI CLIP and save them for fast retrieval.
This script scans all images in the dataset folder and creates embeddings that can be searched.
"""

import argparse
import os
import pickle
from pathlib import Path
from typing import List, Tuple

import clip
import torch
from PIL import Image
from tqdm import tqdm


def find_all_images(dataset_path: str) -> List[Tuple[str, str]]:
    """
    Find all image files in the dataset directory.

    Args:
        dataset_path: Path to the dataset folder

    Returns:
        List of tuples (image_path, category)
    """
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
    images = []

    dataset_dir = Path(dataset_path)
    for category_dir in sorted(dataset_dir.iterdir()):
        if category_dir.is_dir():
            category_name = category_dir.name
            for img_file in category_dir.iterdir():
                if img_file.suffix.lower() in image_extensions:
                    images.append((str(img_file), category_name))

    return images


def generate_embeddings(
    dataset_path: str,
    output_file: str = "embeddings-big.pkl",
    model_name: str = "ViT-B/32",
    device: str = None,
    batch_size: int = 1
):
    """
    Generate CLIP embeddings for all images in the dataset.

    Args:
        dataset_path: Path to the dataset folder
        output_file: Where to save the embeddings
        model_name: CLIP model to use (ViT-B/32, ViT-B/16, ViT-L/14)
        device: Device to use ('cuda' or 'cpu'). Auto-detected if None.
        batch_size: Number of images to process simultaneously (default: 1)
    """
    # Auto-detect device
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"

    print(f"Using device: {device}")

    # Load CLIP model
    print(f"Loading CLIP model: {model_name}")
    model, preprocess = clip.load(model_name, device=device)

    # Find all images
    print(f"Scanning dataset: {dataset_path}")
    image_files = find_all_images(dataset_path)
    print(f"Found {len(image_files)} images")

    # Generate embeddings
    image_embeddings = []
    image_paths = []
    categories = []
    failed_images = []

    print(f"Generating embeddings (batch_size={batch_size})...")
    with torch.no_grad():
        # Process images in batches
        for i in tqdm(range(0, len(image_files), batch_size)):
            batch = image_files[i:i+batch_size]

            # Collect preprocessed images for this batch
            batch_images = []
            batch_metadata = []

            for img_path, category in batch:
                try:
                    # Load and preprocess image
                    image = Image.open(img_path).convert('RGB')
                    image_tensor = preprocess(image)
                    batch_images.append(image_tensor)
                    batch_metadata.append((img_path, category))
                except Exception as e:
                    print(f"\nError loading {img_path}: {e}")
                    failed_images.append(img_path)

            # Skip if no images loaded successfully in this batch
            if not batch_images:
                continue

            try:
                # Stack into batched tensor and move to device
                batch_input = torch.stack(batch_images).to(device)

                # Generate embeddings for entire batch
                batch_embeddings = model.encode_image(batch_input)
                batch_embeddings = batch_embeddings / batch_embeddings.norm(dim=-1, keepdim=True)  # Normalize

                # Store results for each image in batch
                for idx, (img_path, category) in enumerate(batch_metadata):
                    image_embeddings.append(batch_embeddings[idx].cpu().numpy())
                    image_paths.append(img_path)
                    categories.append(category)

            except Exception as e:
                print(f"\nError processing batch starting at index {i}: {e}")
                # Fall back to processing individually for this batch
                for img_path, category in batch_metadata:
                    try:
                        image = Image.open(img_path).convert('RGB')
                        image_input = preprocess(image).unsqueeze(0).to(device)
                        embedding = model.encode_image(image_input)
                        embedding = embedding / embedding.norm(dim=-1, keepdim=True)
                        image_embeddings.append(embedding.cpu().numpy())
                        image_paths.append(img_path)
                        categories.append(category)
                    except Exception as e2:
                        print(f"\nError processing {img_path}: {e2}")
                        failed_images.append(img_path)

    # Save embeddings and metadata
    data = {
        'embeddings': image_embeddings,
        'image_paths': image_paths,
        'categories': categories,
        'model_name': model_name,
        'failed_images': failed_images
    }

    print(f"\nSaving embeddings to {output_file}...")
    with open(output_file, 'wb') as f:
        pickle.dump(data, f)

    print(f"\nSuccessfully processed {len(image_paths)} images")
    if failed_images:
        print(f"Failed to process {len(failed_images)} images")

    return data


if __name__ == "__main__":
    # Parse command-line arguments
    parser = argparse.ArgumentParser(
        description="Generate CLIP embeddings for images in a dataset"
    )
    parser.add_argument(
        "--dataset-path",
        type=str,
        default="dataset-big",
        help="Path to the dataset folder (default: dataset-big)"
    )
    parser.add_argument(
        "--output-file",
        type=str,
        default="embeddings-big.pkl",
        help="Output file for embeddings (default: embeddings-big.pkl)"
    )
    parser.add_argument(
        "--model-name",
        type=str,
        default="ViT-B/32",
        help="CLIP model to use (default: ViT-B/32)"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=1,
        help="Number of images to process simultaneously (default: 1)"
    )

    args = parser.parse_args()

    # Generate embeddings
    generate_embeddings(
        dataset_path=args.dataset_path,
        output_file=args.output_file,
        model_name=args.model_name,
        batch_size=args.batch_size
    )
