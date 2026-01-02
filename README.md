# CLIP Image Search Application

A natural language image search engine powered by OpenAI's CLIP model and FAISS vector database. Search through your furniture image dataset using natural language queries.

## Features

- **Natural Language Search**: Find images using plain English descriptions
- **Image-based Search**: Upload images to find visually similar results
- **GPU Acceleration**: Leverages NVIDIA GPU for fast embedding generation and search
- **Vector Search**: Uses FAISS for efficient similarity search
- **Semantic Understanding**: CLIP understands the meaning behind your queries
- **1,401 Images**: Pre-indexed furniture dataset across 19 categories
- **Web Application**: Modern web UI built with Vue 3 and TailwindCSS (see `image-search-web/`)

## Installation

1. **Activate the virtual environment:**
```bash
source venv/bin/activate
```

2. **Dependencies are already installed**, but if you need to reinstall:
```bash
export TMPDIR=/mnt/ssd2/tmp
pip install --cache-dir=/mnt/ssd2/tmp -r requirements.txt
```

## Usage

### Web Application (Recommended)

For the best experience, use the web application:

```bash
# Terminal 1: Start backend
cd image-search-web/backend
../../venv/bin/python main.py

# Terminal 2: Start frontend
cd image-search-web/frontend
npm run dev
```

Then open http://localhost:3111 in your browser.

See `image-search-web/README.md` for detailed documentation.

### Command-Line Interface

Run the interactive search application:

```bash
python search.py
```

Then enter:
- **Text queries** for semantic search:
  - "comfortable chair for office"
  - "modern dining table"
  - "outdoor garden furniture"
  - "bed for small bedroom"
  - "elegant sofa"
- **Image file paths** to find visually similar images:
  - "dataset/chair/example.jpg"
  - "/path/to/your/image.png"

### Programmatic Search

```python
from search import ImageSearchEngine

# Initialize the engine
engine = ImageSearchEngine()

# Text-based search
results = engine.search("comfortable office chair", top_k=5)

for result in results:
    print(f"{result['image_path']} - Score: {result['similarity']:.4f}")

# Image-based search (find similar images)
results = engine.search_by_image("dataset/chair/example.jpg", top_k=5)

for result in results:
    print(f"{result['image_path']} - Score: {result['similarity']:.4f}")
```

### Regenerate Embeddings

If you add new images to the dataset, regenerate the embeddings:

```bash
python generate_embeddings.py
```

## Project Structure

```
openai-clip/
├── dataset/                 # Image dataset organized by category
│   ├── bench/
│   ├── cabinet/
│   ├── chair/
│   ├── dining table/
│   └── ...
├── image-search-web/        # Web application
│   ├── backend/            # FastAPI backend
│   │   ├── main.py
│   │   └── requirements.txt
│   ├── frontend/           # Vue 3 + Vite frontend
│   │   ├── src/
│   │   ├── package.json
│   │   └── ...
│   └── README.md
├── venv/                    # Python virtual environment
├── embeddings.pkl           # Pre-computed CLIP embeddings
├── generate_embeddings.py   # Script to generate embeddings
├── search.py               # CLI search application
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## How It Works

1. **Embedding Generation**: The `generate_embeddings.py` script processes all images in the dataset folder using CLIP's ViT-B/32 model, creating 512-dimensional embeddings for each image.

2. **Vector Database**: Embeddings are stored in a FAISS index for efficient similarity search using GPU acceleration.

3. **Query Processing**: When you enter a search query, it's converted to an embedding using the same CLIP model.

4. **Similarity Search**: FAISS finds the most similar image embeddings using cosine similarity (inner product).

5. **Results**: The top matching images are returned with their similarity scores.

## Performance

- **GPU**: NVIDIA GPU with CUDA support (automatically detected)
- **Model**: CLIP ViT-B/32 (balance between speed and accuracy)
- **Search Speed**: Near-instant (<100ms) for most queries
- **Embedding Generation**: ~15 seconds for 1,401 images

## Categories

The dataset includes the following furniture categories:
- bench, cabinet, chair, corner sofa, dining chair
- dining table, double bed, garden chair, garden table
- loft bed, mattress, office chair, ottoman
- single bed, sofa, sofa bed, stool, table, other

## Technical Details

- **CLIP Model**: OpenAI's Contrastive Language-Image Pre-training
- **Vector DB**: FAISS (Facebook AI Similarity Search) with GPU support
- **Framework**: PyTorch with CUDA 11.8
- **Embedding Dimension**: 512
- **Similarity Metric**: Cosine similarity (normalized inner product)
