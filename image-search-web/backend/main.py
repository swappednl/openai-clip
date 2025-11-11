#!/usr/bin/env python3
"""
FastAPI backend for CLIP image search web application.
Provides REST API endpoints for text and image-based search.
"""

import io
import os
import pickle
from pathlib import Path
from typing import Optional

import clip
import faiss
import numpy as np
import torch
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel

# Initialize FastAPI app
app = FastAPI(title="CLIP Image Search API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchResult(BaseModel):
    """Search result model."""
    image_path: str
    category: str
    similarity: float
    rank: int
    filename: str


class TextSearchRequest(BaseModel):
    """Text search request model."""
    query: str
    top_k: int = 10


class ImageSearchEngine:
    """CLIP-based image search engine."""

    def __init__(self, embeddings_file: str = "../../embeddings-big.pkl"):
        """Initialize the search engine."""
        # Auto-detect device
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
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
            index_flat = faiss.IndexFlatIP(embeddings_array.shape[1])
            self.index = faiss.index_cpu_to_gpu(res, 0, index_flat)
        else:
            self.index = faiss.IndexFlatIP(embeddings_array.shape[1])

        self.index.add(embeddings_array)
        print(f"Indexed {len(self.image_paths)} images")

    def search(self, query: str, top_k: int = 10):
        """Search for images matching the text query."""
        with torch.no_grad():
            text_tokens = clip.tokenize([query]).to(self.device)
            text_embedding = self.model.encode_text(text_tokens)
            text_embedding = text_embedding / text_embedding.norm(dim=-1, keepdim=True)
            text_embedding = text_embedding.cpu().numpy().astype('float32')

        similarities, indices = self.index.search(text_embedding, top_k)

        results = []
        for idx, score in zip(indices[0], similarities[0]):
            results.append({
                'image_path': self.image_paths[idx],
                'category': self.categories[idx],
                'similarity': float(score),
                'rank': len(results) + 1,
                'filename': os.path.basename(self.image_paths[idx])
            })

        return results

    def search_by_image(self, image: Image.Image, top_k: int = 10):
        """Search for similar images using an image."""
        image_input = self.preprocess(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            image_embedding = self.model.encode_image(image_input)
            image_embedding = image_embedding / image_embedding.norm(dim=-1, keepdim=True)
            image_embedding = image_embedding.cpu().numpy().astype('float32')

        similarities, indices = self.index.search(image_embedding, top_k)

        results = []
        for idx, score in zip(indices[0], similarities[0]):
            results.append({
                'image_path': self.image_paths[idx],
                'category': self.categories[idx],
                'similarity': float(score),
                'rank': len(results) + 1,
                'filename': os.path.basename(self.image_paths[idx])
            })

        return results


# Initialize search engine
print("Initializing search engine...")
search_engine = ImageSearchEngine()
print("Search engine ready!")


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "CLIP Image Search API", "status": "ready"}


@app.post("/api/search/text", response_model=list[SearchResult])
async def search_text(request: TextSearchRequest):
    """Search for images using text query."""
    try:
        results = search_engine.search(request.query, request.top_k)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/search/image", response_model=list[SearchResult])
async def search_image(
    file: UploadFile = File(...),
    top_k: int = Form(10)
):
    """Search for images using an uploaded image."""
    try:
        # Read uploaded image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert('RGB')

        # Perform search
        results = search_engine.search_by_image(image, top_k)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/image/{image_path:path}")
async def get_image(image_path: str):
    """Serve an image file."""
    full_path = f"../../dataset-big/{image_path}"
    if not os.path.exists(full_path):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(full_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
