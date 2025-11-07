# CLAUDE.md - Project Memory

## Project Overview
This is a CLIP-based image search application that allows users to search through a furniture dataset using natural language queries. The application uses OpenAI's CLIP model for embedding generation and FAISS for efficient vector similarity search.

## Dataset Information
- **Location**: `dataset/` folder in project root
- **Total Images**: 1,401 furniture images
- **Format**: JPG images
- **Organization**: Organized into 19 category subdirectories
- **Categories**: bench, cabinet, chair, corner sofa, dining chair, dining table, double bed, garden chair, garden table, loft bed, mattress, office chair, other, ottoman, single bed, sofa, sofa bed, stool, table

## Technical Architecture

### Components
1. **generate_embeddings.py**: Generates CLIP embeddings for all images in the dataset
   - Uses CLIP ViT-B/32 model (good balance between speed and accuracy)
   - Processes all images and creates normalized 512-dimensional embeddings
   - Saves embeddings to `embeddings.pkl` for fast loading
   - Takes ~15 seconds to process all 1,401 images on GPU

2. **search.py**: Interactive search application
   - Loads pre-computed embeddings from `embeddings.pkl`
   - Uses FAISS GPU-accelerated index for fast similarity search
   - Converts text queries to embeddings using CLIP
   - Returns top-k most similar images with similarity scores
   - Supports both text-to-image and image-to-image search
   - Interactive interface automatically detects query type (text or image file path)
   - Automatically opens found images in default system image viewer

3. **test_search.py**: Automated testing script with sample queries

4. **image-search-web/**: Modern web application
   - **Backend (FastAPI)**: REST API serving search functionality
     - Text search endpoint: POST /api/search/text
     - Image search endpoint: POST /api/search/image
     - Image serving: GET /api/image/{path}
     - Uses same CLIP + FAISS engine as CLI
   - **Frontend (Vue 3 + Vite + TailwindCSS)**:
     - Responsive grid layout
     - Dual search modes (text/image upload)
     - Interactive image modal with keyboard navigation
     - Configurable max results
     - Beautiful modern UI

### Dependencies
- **PyTorch**: 2.7.1+cu118 (CUDA 11.8 support)
- **CLIP**: OpenAI's Contrastive Language-Image Pre-training model
- **FAISS-GPU**: 1.7.2 (Facebook AI Similarity Search with GPU acceleration)
- **NumPy**: 1.26.4 (Note: Must be <2.0 for FAISS compatibility)
- **Pillow**: For image loading
- **tqdm**: Progress bars

## Environment Setup

### Virtual Environment
- **Location**: `venv/` folder
- **Python Version**: 3.10
- **Activation**: `source venv/bin/activate`

### Important Configuration
- **Tmp/Cache Directory**: `/mnt/ssd2/tmp` (used for pip caching during installation)
- **GPU Support**: NVIDIA GPU with CUDA support is available and being used
- **Device**: Automatically detected (uses CUDA if available, falls back to CPU)

### Installation Commands
```bash
# Create virtual environment
python3 -m venv venv

# Install dependencies with custom tmp directory
export TMPDIR=/mnt/ssd2/tmp
venv/bin/pip install --cache-dir=/mnt/ssd2/tmp torch torchvision --index-url https://download.pytorch.org/whl/cu118
venv/bin/pip install --cache-dir=/mnt/ssd2/tmp git+https://github.com/openai/CLIP.git faiss-gpu tqdm
venv/bin/pip install --cache-dir=/mnt/ssd2/tmp "numpy<2"  # Important: FAISS requires NumPy <2.0
```

## Usage

### Generate Embeddings
```bash
python generate_embeddings.py
```
This creates `embeddings.pkl` file containing all image embeddings.

### Web Application (Recommended)
```bash
# Terminal 1: Start backend (from project root)
cd image-search-web/backend
../../venv/bin/python main.py

# Terminal 2: Start frontend (from project root)
cd image-search-web/frontend
npm run dev
```
Then open http://localhost:3000 in your browser.

Features:
- Beautiful responsive UI
- Text and image upload search modes
- Interactive image modal with keyboard navigation (← →  ESC)
- Adjustable max results (5, 10, 20, 50)

### CLI Interactive Search
```bash
python search.py
```
Then enter:
- **Text queries** for semantic search:
  - "comfortable office chair"
  - "modern dining table"
  - "outdoor garden furniture"
- **Image file paths** to find visually similar images:
  - "dataset/chair/example.jpg"
  - "/path/to/your/image.png"

### Run Tests
```bash
python test_search.py
```

## Key Files
- `dataset/`: Image dataset organized by category
- `embeddings.pkl`: Pre-computed CLIP embeddings (auto-generated)
- `generate_embeddings.py`: Embedding generation script
- `search.py`: Main search application
- `test_search.py`: Automated testing
- `requirements.txt`: Python dependencies
- `README.md`: User-facing documentation
- `CLAUDE.md`: This file (project memory for Claude)

## Performance Notes
- **Embedding Generation**: ~15 seconds for 1,401 images on GPU
- **Search Speed**: Near-instant (<100ms) for most queries
- **Model**: ViT-B/32 (smaller, faster) vs ViT-L/14 (larger, more accurate)
- **Vector Dimension**: 512
- **Similarity Metric**: Cosine similarity (normalized inner product)

## Known Issues & Solutions

### NumPy Version Compatibility
**Issue**: FAISS 1.7.2 is compiled with NumPy 1.x and doesn't work with NumPy 2.x
**Solution**: Install `numpy<2` explicitly after installing other dependencies

### Python Output Buffering
**Issue**: When running Python scripts in background mode, output may be buffered
**Solution**: Use `python -u` flag for unbuffered output

## How CLIP Works
CLIP (Contrastive Language-Image Pre-training) creates a shared embedding space for both images and text. This allows:
1. Converting images to embeddings using the vision encoder
2. Converting text to embeddings using the text encoder
3. Measuring similarity between any image and text in the shared space
4. Finding images that match a text description by computing embedding similarity

## Vector Search with FAISS
- FAISS (Facebook AI Similarity Search) provides efficient similarity search
- Uses `IndexFlatIP` (flat index with inner product) for exact search
- GPU acceleration significantly speeds up both indexing and search
- Inner product on normalized vectors = cosine similarity

## Future Enhancements (Ideas)
- Add web UI for easier interaction
- Support for uploading custom images for image-to-image search
- Category filtering in search results
- Batch search capabilities
- Different CLIP models (ViT-L/14 for higher accuracy)
- Image result visualization
- Search history and favorites

## Important Commands
```bash
# Activate environment
source venv/bin/activate

# Regenerate embeddings (if dataset changes)
python generate_embeddings.py

# Run interactive search
python search.py

# Run tests
python test_search.py
```

## Directory Structure
```
openai-clip/
├── dataset/                  # 1,401 furniture images in 19 categories
├── venv/                     # Python virtual environment
├── embeddings.pkl            # Pre-computed CLIP embeddings
├── generate_embeddings.py    # Embedding generation script
├── search.py                 # Interactive search application
├── test_search.py            # Automated testing
├── requirements.txt          # Python dependencies
├── README.md                 # User documentation
└── CLAUDE.md                 # This file (project memory)
```

## Quick Start for Future Sessions
1. Activate virtual environment: `source venv/bin/activate`
2. Run search: `python search.py`
3. If dataset changes: `python generate_embeddings.py`

## Test Results
The application successfully finds relevant images for queries:
- "comfortable office chair" → Returns office chairs and regular chairs
- "modern dining table" → Returns dining tables
- "outdoor garden furniture" → Returns garden chairs and outdoor furniture
- "bed for bedroom" → Returns double beds
- "elegant sofa" → Returns sofas and corner sofas

Similarity scores typically range from 0.25-0.35, which is normal for CLIP embeddings.
