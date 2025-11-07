# CLIP Image Search Web Application

A modern web application for searching images using natural language or image uploads. Built with Vue 3, TailwindCSS, and FastAPI.

## Features

- **Dual Search Modes**
  - Text-based semantic search
  - Image upload for visual similarity search

- **Beautiful UI**
  - Responsive grid layout
  - Smooth animations and transitions
  - Modern design with TailwindCSS

- **Image Modal**
  - Click any result to view larger version
  - Keyboard navigation (← → arrow keys)
  - Click on image sides to navigate
  - Displays detailed metadata

- **Configurable**
  - Adjustable max results (5, 10, 20, 50)
  - Real-time search updates

## Architecture

### Backend (FastAPI)
- Located in `backend/`
- Provides REST API endpoints
- Serves image files
- Uses CLIP for embeddings
- FAISS for vector search

### Frontend (Vue 3 + Vite)
- Located in `frontend/`
- Modern Vue 3 Composition API
- TailwindCSS for styling
- Responsive design
- Interactive image modal

## Installation

### Backend Setup

1. Install backend dependencies:
```bash
cd backend
pip install -r requirements.txt
```

Note: Use the virtual environment from the main project to avoid reinstalling packages.

### Frontend Setup

1. Install Node.js dependencies:
```bash
cd frontend
npm install
```

## Running the Application

### Start Backend Server

From the `backend/` directory:
```bash
python main.py
```

Backend will run on http://localhost:8000

### Start Frontend Dev Server

From the `frontend/` directory:
```bash
npm run dev
```

Frontend will run on http://localhost:3000

## Usage

1. Open http://localhost:3000 in your browser

2. **Text Search:**
   - Click "Text Search" tab
   - Enter a description (e.g., "comfortable office chair")
   - Press Enter or click Search

3. **Image Search:**
   - Click "Image Search" tab
   - Click to upload an image
   - Click Search button

4. **View Results:**
   - Results appear in a responsive grid
   - Click any image to open modal
   - Use arrow keys or click image sides to navigate
   - Press ESC to close modal

5. **Adjust Settings:**
   - Change "Max Results" dropdown to control result count

## API Endpoints

### POST /api/search/text
Search by text query
```json
{
  "query": "comfortable chair",
  "top_k": 10
}
```

### POST /api/search/image
Search by uploaded image
- Form data with `file` and `top_k` fields

### GET /api/image/{path}
Retrieve image file

## Build for Production

### Frontend
```bash
cd frontend
npm run build
```

Built files will be in `frontend/dist/`

## Technologies

- **Frontend:**
  - Vue 3 (Composition API)
  - Vite
  - TailwindCSS
  - JavaScript

- **Backend:**
  - FastAPI
  - Uvicorn
  - OpenAI CLIP
  - FAISS (GPU)
  - PyTorch

## Project Structure

```
image-search-web/
├── backend/
│   ├── main.py              # FastAPI application
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── ImageModal.vue
│   │   ├── App.vue          # Main application
│   │   ├── main.js          # Entry point
│   │   └── style.css        # Tailwind styles
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── postcss.config.js
└── README.md
```
