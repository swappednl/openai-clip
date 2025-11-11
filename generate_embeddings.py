#!/usr/bin/env python3
"""
Generate image embeddings using OpenAI CLIP and save them for fast retrieval.
This script scans all images in the dataset folder and creates embeddings that can be searched.
"""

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
    device: str = None
):
    """
    Generate CLIP embeddings for all images in the dataset.

    Args:
        dataset_path: Path to the dataset folder
        output_file: Where to save the embeddings
        model_name: CLIP model to use (ViT-B/32, ViT-B/16, ViT-L/14)
        device: Device to use ('cuda' or 'cpu'). Auto-detected if None.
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

    print("Generating embeddings...")
    with torch.no_grad():
        for img_path, category in tqdm(image_files):
            try:
                # Load and preprocess image
                image = Image.open(img_path).convert('RGB')
                image_input = preprocess(image).unsqueeze(0).to(device)

                # Generate embedding
                embedding = model.encode_image(image_input)
                embedding = embedding / embedding.norm(dim=-1, keepdim=True)  # Normalize

                # Store results
                image_embeddings.append(embedding.cpu().numpy())
                image_paths.append(img_path)
                categories.append(category)

            except Exception as e:
                print(f"\nError processing {img_path}: {e}")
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
    # Configuration
    DATASET_PATH = "dataset-big"
    OUTPUT_FILE = "embeddings-big.pkl"
    MODEL_NAME = "ViT-B/32"  # Good balance between speed and accuracy

    # Generate embeddings
    generate_embeddings(
        dataset_path=DATASET_PATH,
        output_file=OUTPUT_FILE,
        model_name=MODEL_NAME
    )
