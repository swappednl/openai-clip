#!/usr/bin/env python3
"""
Visualize CLIP embeddings using dimensionality reduction (UMAP or t-SNE).
Creates an interactive 2D plot using Plotly.js directly in a custom HTML page.
"""

import argparse
import json
import pickle
from pathlib import Path

import numpy as np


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
            max_iter=1000,
            metric='cosine',
            verbose=1
        )
        reduced = reducer.fit_transform(embeddings_array)
        print("t-SNE reduction complete!")

    print(f"Output shape: {reduced.shape}")
    return reduced


def create_plot_data(reduced_embeddings, image_paths, categories, plot_3d=False):
    """
    Create plot data structure for Plotly.js.

    Args:
        reduced_embeddings: 2D or 3D coordinates
        image_paths: List of image file paths
        categories: List of category labels
        plot_3d: Whether to create a 3D plot

    Returns:
        Dictionary with plot data and layout
    """
    print("\nPreparing plot data...")

    # Get unique categories and create color mapping
    unique_categories = sorted(set(categories))
    print(f"Found {len(unique_categories)} categories")

    # Create color palette
    import colorsys
    n_colors = len(unique_categories)
    colors = []
    for i in range(n_colors):
        hue = i / n_colors
        rgb = colorsys.hsv_to_rgb(hue, 0.7, 0.9)
        colors.append(f'rgb({int(rgb[0]*255)},{int(rgb[1]*255)},{int(rgb[2]*255)})')

    category_colors = {cat: colors[i] for i, cat in enumerate(unique_categories)}

    # Group data by category for separate traces
    traces = []
    for category in unique_categories:
        # Get indices for this category
        indices = [i for i, cat in enumerate(categories) if cat == category]

        # Create hover text and custom data (for selection handling)
        hover_texts = []
        custom_data = []
        for idx in indices:
            filename = Path(image_paths[idx]).name
            hover_texts.append(f"Category: {category}<br>File: {filename}")
            # Store image path and category for each point
            custom_data.append([image_paths[idx], category, filename])

        if plot_3d:
            trace = {
                'type': 'scatter3d',
                'mode': 'markers',
                'name': category,
                'x': [float(reduced_embeddings[i, 0]) for i in indices],
                'y': [float(reduced_embeddings[i, 1]) for i in indices],
                'z': [float(reduced_embeddings[i, 2]) for i in indices],
                'text': hover_texts,
                'customdata': custom_data,
                'hovertemplate': '%{text}<extra></extra>',
                'marker': {
                    'size': 3,
                    'color': category_colors[category],
                    'opacity': 0.7
                }
            }
        else:
            trace = {
                'type': 'scatter',
                'mode': 'markers',
                'name': category,
                'x': [float(reduced_embeddings[i, 0]) for i in indices],
                'y': [float(reduced_embeddings[i, 1]) for i in indices],
                'text': hover_texts,
                'customdata': custom_data,
                'hovertemplate': '%{text}<extra></extra>',
                'marker': {
                    'size': 5,
                    'color': category_colors[category],
                    'opacity': 0.7
                }
            }

        traces.append(trace)

    # Create layout
    title = 'CLIP Embeddings Visualization (3D)' if plot_3d else 'CLIP Embeddings Visualization (2D)'

    layout = {
        'title': title,
        'width': 1000,  # Reduced to make room for sidebar
        'height': 900,
        'hovermode': 'closest',
        'legend': {
            'yanchor': 'top',
            'y': 0.99,
            'xanchor': 'left',
            'x': 0.01
        }
    }

    if plot_3d:
        layout['scene'] = {
            'xaxis': {'title': 'Component 1'},
            'yaxis': {'title': 'Component 2'},
            'zaxis': {'title': 'Component 3'}
        }
    else:
        layout['xaxis'] = {'title': 'Component 1'}
        layout['yaxis'] = {'title': 'Component 2'}

    return {
        'data': traces,
        'layout': layout
    }


def create_html_page(plot_data, output_file='embeddings_visualization.html'):
    """
    Create a custom HTML page with embedded Plotly.js and data.

    Args:
        plot_data: Dictionary with plot data and layout
        output_file: Where to save the HTML file
    """
    print(f"\nGenerating HTML page with Plotly.js...")

    # Convert plot data to JSON
    plot_json = json.dumps(plot_data, indent=2)

    # HTML template
    html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CLIP Embeddings Visualization</title>
    <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 20px;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
                'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue', sans-serif;
            background-color: #f5f5f5;
        }}

        .container {{
            max-width: 1800px;
            margin: 0 auto;
            display: flex;
            gap: 20px;
        }}

        .main-panel {{
            flex: 1;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}

        .sidebar {{
            width: 400px;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            max-height: calc(100vh - 40px);
            overflow-y: auto;
            position: sticky;
            top: 20px;
        }}

        h1 {{
            color: #333;
            margin-top: 0;
            font-size: 24px;
        }}

        h2 {{
            color: #555;
            margin-top: 0;
            font-size: 18px;
            border-bottom: 2px solid #e0e0e0;
            padding-bottom: 10px;
        }}

        #plotDiv {{
            width: 100%;
            height: 900px;
        }}

        .info {{
            color: #666;
            margin-bottom: 20px;
            font-size: 14px;
        }}

        .selection-info {{
            color: #666;
            margin-bottom: 15px;
            font-size: 14px;
            font-style: italic;
        }}

        .no-selection {{
            color: #999;
            text-align: center;
            padding: 40px 20px;
            font-style: italic;
        }}

        .image-item {{
            margin-bottom: 20px;
            padding: 15px;
            background-color: #f9f9f9;
            border-radius: 6px;
            border: 1px solid #e0e0e0;
        }}

        .image-item img {{
            width: 100%;
            height: auto;
            border-radius: 4px;
            margin-bottom: 10px;
            cursor: pointer;
            transition: transform 0.2s;
        }}

        .image-item img:hover {{
            transform: scale(1.02);
        }}

        .image-info {{
            font-size: 13px;
        }}

        .image-category {{
            font-weight: bold;
            color: #2563eb;
            margin-bottom: 5px;
        }}

        .image-filename {{
            color: #666;
            word-break: break-all;
            font-family: 'Courier New', monospace;
            font-size: 12px;
        }}

        .image-path {{
            color: #999;
            font-size: 11px;
            margin-top: 5px;
            word-break: break-all;
        }}

        .selection-count {{
            background-color: #2563eb;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            display: inline-block;
            font-size: 14px;
            font-weight: bold;
            margin-bottom: 15px;
        }}

        /* Scrollbar styling */
        .sidebar::-webkit-scrollbar {{
            width: 8px;
        }}

        .sidebar::-webkit-scrollbar-track {{
            background: #f1f1f1;
            border-radius: 4px;
        }}

        .sidebar::-webkit-scrollbar-thumb {{
            background: #888;
            border-radius: 4px;
        }}

        .sidebar::-webkit-scrollbar-thumb:hover {{
            background: #555;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="main-panel">
            <h1>CLIP Embeddings Visualization</h1>
            <div class="info">
                Interactive visualization of CLIP embeddings reduced to 2D/3D space.
                Use <strong>lasso select</strong> or <strong>box select</strong> tools to select points.
                Selected images will appear in the sidebar on the right.
            </div>
            <div id="plotDiv"></div>
        </div>

        <div class="sidebar">
            <h2>Selected Images</h2>
            <div id="selectionInfo" class="no-selection">
                Use the lasso or box select tool to select points on the chart
            </div>
        </div>
    </div>

    <script>
        // Plot data embedded from Python
        const plotData = {plot_json};

        // Render the plot using Plotly.js
        Plotly.newPlot('plotDiv', plotData.data, plotData.layout, {{
            responsive: true,
            displayModeBar: true,
            displaylogo: false,
            modeBarButtonsToRemove: []  // Enable all selection tools including lasso2d and select2d
        }});

        // Handle selection events
        const plotDiv = document.getElementById('plotDiv');
        const selectionInfo = document.getElementById('selectionInfo');

        plotDiv.on('plotly_selected', function(eventData) {{
            if (!eventData || !eventData.points || eventData.points.length === 0) {{
                selectionInfo.innerHTML = '<div class="no-selection">No points selected</div>';
                return;
            }}

            // Collect selected points data
            const selectedPoints = eventData.points.map(point => {{
                // customdata contains [image_path, category, filename]
                return {{
                    imagePath: point.customdata[0],
                    category: point.customdata[1],
                    filename: point.customdata[2]
                }};
            }});

            console.log(`Selected ${{selectedPoints.length}} points`);

            // Display selected images
            let html = `<div class="selection-count">${{selectedPoints.length}} images selected</div>`;

            const basePath = '/mnt/ssd2/WeDevelop/swapped/openai-clip/';

            selectedPoints.forEach((point, index) => {{
                // Convert path to file:// URL for local viewing
                const fileUrl = 'file://' + basePath + point.imagePath;

                html += `
                    <div class="image-item">
                        <img src="${{fileUrl}}"
                             alt="${{point.filename}}"
                             onerror="this.style.display='none'; this.nextElementSibling.style.display='block';">
                        <div style="display:none; padding: 20px; background: #fee; border: 1px solid #fcc; border-radius: 4px; text-align: center;">
                            Image preview not available<br>
                            <small>Browser security may prevent local file display</small>
                        </div>
                        <div class="image-info">
                            <div class="image-category">${{point.category}}</div>
                            <div class="image-filename">${{point.filename}}</div>
                            <div class="image-path">${{point.imagePath}}</div>
                        </div>
                    </div>
                `;
            }});

            selectionInfo.innerHTML = html;
        }});

        // Handle deselection
        plotDiv.on('plotly_deselect', function() {{
            selectionInfo.innerHTML = '<div class="no-selection">Use the lasso or box select tool to select points on the chart</div>';
        }});

        // Add some interactivity
        console.log('CLIP Embeddings Visualization loaded');
        console.log('Number of categories:', plotData.data.length);
        console.log('Total points:', plotData.data.reduce((sum, trace) => sum + trace.x.length, 0));
    </script>
</body>
</html>
"""

    # Write HTML file
    print(f"Saving HTML to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_template)

    print(f"✓ Visualization saved! Open {output_file} in your browser.")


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
        description='Visualize CLIP embeddings using Plotly.js in a custom HTML page'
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

    # Create plot data structure
    plot_data = create_plot_data(
        reduced,
        image_paths,
        categories,
        plot_3d=args.three_d
    )

    # Generate custom HTML page
    create_html_page(plot_data, output_file=args.output)

    print("\n✓ Done! You can now explore the embeddings space interactively.")
    print(f"  Open {args.output} in your web browser to view the visualization.")


if __name__ == "__main__":
    main()
