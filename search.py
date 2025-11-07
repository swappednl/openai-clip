#!/usr/bin/env python3
"""
Image search application using CLIP embeddings and FAISS for similarity search.
Search for images using natural language queries.
"""

import os
import pickle
import platform
import subprocess
from pathlib import Path

import clip
import faiss
import numpy as np
import torch
from PIL import Image


class ImageSearchEngine:
    """Search engine for finding images using natural language queries."""

    def __init__(self, embeddings_file: str = "embeddings.pkl", device: str = None):
        """
        Initialize the search engine.

        Args:
            embeddings_file: Path to the pickled embeddings file
            device: Device to use ('cuda' or 'cpu'). Auto-detected if None.
        """
        # Auto-detect device
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        print(f"Using device: {self.device}")

        # Load embeddings
        print(f"Loading embeddings from {embeddings_file}...")
        with open(embeddings_file, 'rb') as f:
            data = pickle.load(f)

        self.image_paths = data['image_paths']
        self.categories = data['categories']
        self.model_name = data['model_name']
        embeddings = data['embeddings']

        # Load CLIP model
        print(f"Loading CLIP model: {self.model_name}")
        self.model, self.preprocess = clip.load(self.model_name, device=self.device)

        # Build FAISS index
        print("Building FAISS index...")
        embeddings_array = np.vstack([e.flatten() for e in embeddings]).astype('float32')

        # Use GPU index if available
        if self.device == "cuda":
            res = faiss.StandardGpuResources()
            index_flat = faiss.IndexFlatIP(embeddings_array.shape[1])  # Inner product for cosine similarity
            self.index = faiss.index_cpu_to_gpu(res, 0, index_flat)
        else:
            self.index = faiss.IndexFlatIP(embeddings_array.shape[1])

        self.index.add(embeddings_array)
        print(f"Indexed {len(self.image_paths)} images")

    def search(self, query: str, top_k: int = 5):
        """
        Search for images matching the query.

        Args:
            query: Natural language search query
            top_k: Number of results to return

        Returns:
            List of tuples (image_path, category, similarity_score)
        """
        # Encode the text query
        with torch.no_grad():
            text_tokens = clip.tokenize([query]).to(self.device)
            text_embedding = self.model.encode_text(text_tokens)
            text_embedding = text_embedding / text_embedding.norm(dim=-1, keepdim=True)
            text_embedding = text_embedding.cpu().numpy().astype('float32')

        # Search in FAISS index
        similarities, indices = self.index.search(text_embedding, top_k)

        # Format results
        results = []
        for idx, score in zip(indices[0], similarities[0]):
            results.append({
                'image_path': self.image_paths[idx],
                'category': self.categories[idx],
                'similarity': float(score),
                'rank': len(results) + 1
            })

        return results

    def search_by_image(self, image_path: str, top_k: int = 5):
        """
        Search for similar images using an image as query.

        Args:
            image_path: Path to the query image
            top_k: Number of results to return

        Returns:
            List of tuples (image_path, category, similarity_score)
        """
        # Load and preprocess image
        image = Image.open(image_path).convert('RGB')
        image_input = self.preprocess(image).unsqueeze(0).to(self.device)

        # Encode the image
        with torch.no_grad():
            image_embedding = self.model.encode_image(image_input)
            image_embedding = image_embedding / image_embedding.norm(dim=-1, keepdim=True)
            image_embedding = image_embedding.cpu().numpy().astype('float32')

        # Search in FAISS index
        similarities, indices = self.index.search(image_embedding, top_k)

        # Format results
        results = []
        for idx, score in zip(indices[0], similarities[0]):
            results.append({
                'image_path': self.image_paths[idx],
                'category': self.categories[idx],
                'similarity': float(score),
                'rank': len(results) + 1
            })

        return results


def open_image(image_path: str):
    """
    Open an image in the default image viewer.

    Args:
        image_path: Path to the image file
    """
    try:
        system = platform.system()
        if system == "Darwin":  # macOS
            subprocess.run(["open", image_path], check=False)
        elif system == "Windows":
            subprocess.run(["start", image_path], shell=True, check=False)
        else:  # Linux and others
            subprocess.run(["xdg-open", image_path], check=False)
    except Exception as e:
        print(f"Warning: Could not open image {image_path}: {e}")


def main():
    """Interactive search interface."""
    import sys

    # Initialize search engine
    try:
        engine = ImageSearchEngine()
    except FileNotFoundError:
        print("Error: embeddings.pkl not found!")
        print("Please run generate_embeddings.py first to create the embeddings.")
        sys.exit(1)

    print("\n" + "="*60)
    print("CLIP Image Search Engine")
    print("="*60)
    print("\nCommands:")
    print("  - Enter a text query to search for images")
    print("  - Enter a file path to search by image")
    print("  - Type 'quit' or 'exit' to quit")
    print("  - Type 'help' for more information")
    print("="*60 + "\n")

    while True:
        query = input("\nEnter search query: ").strip()

        if not query:
            continue

        if query.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break

        if query.lower() == 'help':
            print("\nHow to use:")
            print("  - Text search: Enter any natural language description")
            print("    Examples: 'comfortable chair', 'modern dining table', 'outdoor furniture'")
            print("  - Image search: Enter a path to an image file")
            print("    Examples: 'dataset/chair/image.jpg', '/path/to/your/image.png'")
            print("  - The search uses AI to understand your query semantically")
            continue

        # Check if query is a file path (image search) or text query
        if os.path.isfile(query):
            # Image-based search
            image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'}
            file_ext = os.path.splitext(query)[1].lower()

            if file_ext in image_extensions:
                print(f"\nSearching by image: '{query}'")
                try:
                    results = engine.search_by_image(query, top_k=10)
                except Exception as e:
                    print(f"Error processing image: {e}")
                    continue
            else:
                print(f"Error: '{query}' is not a supported image format")
                print(f"Supported formats: {', '.join(image_extensions)}")
                continue
        else:
            # Text-based search
            print(f"\nSearching for: '{query}'")
            results = engine.search(query, top_k=10)

        # Display results
        print(f"\nTop {len(results)} results:")
        print("-" * 80)
        for result in results:
            print(f"Rank {result['rank']}: {result['image_path']}")
            print(f"  Category: {result['category']}")
            print(f"  Similarity: {result['similarity']:.4f}")
            print()

        # Open images in default viewer
        print(f"Opening {len(results)} images in default viewer...")
        for result in results:
            open_image(result['image_path'])


if __name__ == "__main__":
    main()
