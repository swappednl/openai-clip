#!/usr/bin/env python3
"""
Visualize CLIP embeddings using dimensionality reduction (UMAP or t-SNE).
Creates an interactive 2D plot where each point represents an image.
"""

import argparse
import pickle
import sys
from pathlib import Path

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from tqdm import tqdm


def load_embeddings(embeddings_file: str):
    """Load embeddings from pickle file."""
    print(f"Loading embeddings from {embeddings_file}...")
    with open(embeddings_file, 'rb') as f:
        data = pickle.load(f)

    print(f"Loaded {len(data['image_paths'])} embeddings")
    print(f"Model: {data['model_name']}")
    print(f"Categories: {len(set(data['categories']))}")

    return data


def reduce_dimensions(embeddings, method='umap', n_components=2, random_state=42):
    """
    Reduce embeddings to 2D using UMAP or t-SNE.

    Args:
        embeddings: Array of embeddings (n_samples, n_features)
        method: 'umap' or 'tsne'
        n_components: Number of dimensions (2 or 3)
        random_state: Random seed for reproducibility

    Returns:
        Reduced embeddings (n_samples, n_components)
    """
    print(f"\nReducing dimensions using {method.upper()}...")

    # Convert list of arrays to single numpy array
    if isinstance(embeddings, list):
        embeddings_array = np.vstack([e.flatten() for e in embeddings])
    else:
        embeddings_array = embeddings

    print(f"Input shape: {embeddings_array.shape}")

    if method.lower() == 'umap':
        try:
            from umap import UMAP
            reducer = UMAP(
                n_components=n_components,
                random_state=random_state,
                n_neighbors=15,
                min_dist=0.1,
                metric='cosine',
                verbose=True
            )
            reduced = reducer.fit_transform(embeddings_array)
            print("UMAP reduction complete!")

        except ImportError:
            print("UMAP not installed. Install with: pip install umap-learn")
            print("Falling back to t-SNE...")
            method = 'tsne'

    if method.lower() == 'tsne':
        from sklearn.manifold import TSNE
        # t-SNE can be slow for large datasets, so we might need to adjust parameters
        perplexity = min(30, len(embeddings_array) - 1)
        reducer = TSNE(
            n_components=n_components,
            random_state=random_state,
            perplexity=perplexity,
            n_iter=1000,
            verbose=1
        )
        reduced = reducer.fit_transform(embeddings_array)
        print("t-SNE reduction complete!")

    print(f"Output shape: {reduced.shape}")
    return reduced


def create_interactive_plot(
    reduced_embeddings,
    image_paths,
    categories,
    output_file='embeddings_visualization.html',
    plot_3d=False
):
    """
    Create an interactive plotly visualization.

    Args:
        reduced_embeddings: 2D or 3D coordinates
        image_paths: List of image file paths
        categories: List of category labels
        output_file: Where to save the HTML file
        plot_3d: Whether to create a 3D plot
    """
    print("\nCreating interactive plot...")

    # Get unique categories and assign colors
    unique_categories = sorted(set(categories))
    print(f"Found {len(unique_categories)} categories")

    # Create hover text with image info
    hover_texts = []
    for img_path, cat in zip(image_paths, categories):
        filename = Path(img_path).name
        hover_texts.append(f"Category: {cat}<br>File: {filename}")

    if plot_3d:
        # 3D scatter plot
        fig = px.scatter_3d(
            x=reduced_embeddings[:, 0],
            y=reduced_embeddings[:, 1],
            z=reduced_embeddings[:, 2],
            color=categories,
            hover_name=hover_texts,
            labels={'color': 'Category'},
            title='CLIP Embeddings Visualization (3D)',
            opacity=0.7
        )

        fig.update_traces(marker=dict(size=3))

    else:
        # 2D scatter plot
        fig = px.scatter(
            x=reduced_embeddings[:, 0],
            y=reduced_embeddings[:, 1],
            color=categories,
            hover_name=hover_texts,
            labels={'color': 'Category'},
            title='CLIP Embeddings Visualization (2D)',
            opacity=0.7
        )

        fig.update_traces(marker=dict(size=5))

    # Update layout for better appearance
    fig.update_layout(
        width=1400,
        height=900,
        hovermode='closest',
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01
        )
    )

    # Save to HTML file
    print(f"Saving visualization to {output_file}...")
    fig.write_html(output_file)
    print(f"✓ Visualization saved! Open {output_file} in your browser.")

    return fig


def create_category_summary(categories):
    """Create a summary of categories and their counts."""
    from collections import Counter

    category_counts = Counter(categories)

    print("\n" + "="*60)
    print("CATEGORY SUMMARY")
    print("="*60)

    for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"{category:30s} {count:6d} images")

    print("="*60)
    print(f"{'TOTAL':30s} {sum(category_counts.values()):6d} images")
    print("="*60)


def main():
    parser = argparse.ArgumentParser(
        description='Visualize CLIP embeddings using dimensionality reduction'
    )
    parser.add_argument(
        'embeddings_file',
        type=str,
        help='Path to embeddings pickle file (e.g., embeddings-big.pkl)'
    )
    parser.add_argument(
        '--method',
        type=str,
        choices=['umap', 'tsne'],
        default='umap',
        help='Dimensionality reduction method (default: umap)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='embeddings_visualization.html',
        help='Output HTML file name (default: embeddings_visualization.html)'
    )
    parser.add_argument(
        '--3d',
        dest='three_d',
        action='store_true',
        help='Create 3D visualization instead of 2D'
    )
    parser.add_argument(
        '--sample',
        type=int,
        default=None,
        help='Sample N images for faster processing (useful for large datasets)'
    )

    args = parser.parse_args()

    # Load embeddings
    data = load_embeddings(args.embeddings_file)

    embeddings = data['embeddings']
    image_paths = data['image_paths']
    categories = data['categories']

    # Show category summary
    create_category_summary(categories)

    # Sample if requested
    if args.sample and args.sample < len(embeddings):
        print(f"\nSampling {args.sample} random images...")
        indices = np.random.choice(len(embeddings), args.sample, replace=False)
        embeddings = [embeddings[i] for i in indices]
        image_paths = [image_paths[i] for i in indices]
        categories = [categories[i] for i in indices]
        print(f"Using {len(embeddings)} images for visualization")

    # Reduce dimensions
    n_components = 3 if args.three_d else 2
    reduced = reduce_dimensions(
        embeddings,
        method=args.method,
        n_components=n_components
    )

    # Create visualization
    fig = create_interactive_plot(
        reduced,
        image_paths,
        categories,
        output_file=args.output,
        plot_3d=args.three_d
    )

    print("\n✓ Done! You can now explore the embeddings space interactively.")
    print(f"  Open {args.output} in your web browser to view the visualization.")


if __name__ == "__main__":
    main()
