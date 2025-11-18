# Backend Server Setup Guide

This guide will help you set up a basic backend server for the AI Photo Search app.

## Option 1: Quick Mock Server (For Testing UI Only)

Create a simple mock server for testing the Android app without AI features.

### Create `mock_server.py`

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime

app = FastAPI(title="Photo Finder Mock API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock data storage
users = {}
photos = {}
search_history = {}

# Models
class AuthRequest(BaseModel):
    email: str
    password: str

class PhotoUploadRequest(BaseModel):
    user_id: str
    photo_id: str
    image_base64: str
    metadata: dict

class SearchRequest(BaseModel):
    user_id: str
    query: str
    limit: int = 20

# Auth endpoints
@app.post("/api/auth/register")
async def register(request: AuthRequest):
    user_id = str(uuid.uuid4())
    token = f"mock_token_{user_id}"
    
    users[user_id] = {
        "email": request.email,
        "token": token
    }
    
    return {
        "success": True,
        "data": {
            "user_id": user_id,
            "email": request.email,
            "token": token,
            "refresh_token": f"refresh_{token}",
            "expires_at": int(datetime.now().timestamp()) + 3600
        }
    }

@app.post("/api/auth/login")
async def login(request: AuthRequest):
    # Mock login - always succeeds
    return await register(request)

# Photo endpoints
@app.post("/api/photos/upload")
async def upload_photo(request: PhotoUploadRequest):
    embedding_id = str(uuid.uuid4())
    
    photos[request.photo_id] = {
        "photo_id": request.photo_id,
        "user_id": request.user_id,
        "embedding_id": embedding_id,
        "metadata": request.metadata,
        "tags": ["outdoor", "nature", "beautiful"]  # Mock tags
    }
    
    return {
        "success": True,
        "data": {
            "photo_id": request.photo_id,
            "embedding_id": embedding_id,
            "tags": ["outdoor", "nature", "beautiful"],
            "status": "indexed",
            "message": "Photo indexed successfully"
        }
    }

@app.post("/api/photos/batch")
async def upload_batch(request: dict):
    results = []
    for photo in request.get("photos", []):
        result = await upload_photo(PhotoUploadRequest(**photo))
        results.append(result["data"])
    
    return {
        "success": True,
        "data": {
            "batch_id": str(uuid.uuid4()),
            "total": len(results),
            "processed": len(results),
            "failed": 0,
            "results": results
        }
    }

# Search endpoint
@app.post("/api/search")
async def search(request: SearchRequest):
    # Mock search - return random photos
    user_photos = [p for p in photos.values() if p["user_id"] == request.user_id]
    
    results = []
    for i, photo in enumerate(user_photos[:request.limit]):
        results.append({
            "photo_id": photo["photo_id"],
            "similarity_score": 0.95 - (i * 0.05),
            "confidence_percentage": 95 - (i * 5),
            "thumbnail_url": f"https://picsum.photos/256?random={i}",
            "timestamp": int(datetime.now().timestamp()),
            "tags": photo["tags"]
        })
    
    return {
        "success": True,
        "data": {
            "query": request.query,
            "result_count": len(results),
            "search_duration_ms": 123,
            "results": results
        }
    }

@app.get("/api/user/profile")
async def get_profile(authorization: str):
    return {
        "success": True,
        "data": {
            "user_id": "test_user",
            "email": "test@example.com",
            "total_photos": len(photos),
            "indexed_photos": len(photos),
            "storage_used_bytes": 1024000,
            "created_at": int(datetime.now().timestamp())
        }
    }

@app.get("/")
async def root():
    return {"message": "Photo Finder Mock API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Run Mock Server

```bash
# Install dependencies
pip install fastapi uvicorn

# Run server
python mock_server.py

# Test
curl http://localhost:8000
```

---

## Option 2: Full AI-Powered Server

### Prerequisites

```bash
# Install Python dependencies
pip install fastapi uvicorn sqlalchemy psycopg2-binary \
            transformers torch pillow python-multipart \
            faiss-cpu numpy pandas
```

### File Structure

```
backend/
├── main.py              # FastAPI app
├── models.py            # Database models
├── ai_service.py        # CLIP model service
├── vector_store.py      # FAISS vector database
├── requirements.txt     # Dependencies
└── .env                 # Configuration
```

### 1. Create `requirements.txt`

```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
python-multipart==0.0.6
transformers==4.35.2
torch==2.1.1
pillow==10.1.0
faiss-cpu==1.7.4
numpy==1.26.2
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-dotenv==1.0.0
```

### 2. Create `ai_service.py`

```python
from transformers import CLIPProcessor, CLIPModel
import torch
from PIL import Image
import io
import base64

class AIService:
    def __init__(self):
        self.model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
        self.processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        self.model.eval()
    
    def get_image_embedding(self, image_base64: str):
        """Generate embedding for an image"""
        # Decode base64
        image_data = base64.b64decode(image_base64)
        image = Image.open(io.BytesIO(image_data)).convert("RGB")
        
        # Process image
        inputs = self.processor(images=image, return_tensors="pt").to(self.device)
        
        # Generate embedding
        with torch.no_grad():
            image_features = self.model.get_image_features(**inputs)
        
        # Normalize
        image_features = image_features / image_features.norm(dim=-1, keepdim=True)
        
        return image_features.cpu().numpy()[0]
    
    def get_text_embedding(self, text: str):
        """Generate embedding for text"""
        # Process text
        inputs = self.processor(text=text, return_tensors="pt", padding=True).to(self.device)
        
        # Generate embedding
        with torch.no_grad():
            text_features = self.model.get_text_features(**inputs)
        
        # Normalize
        text_features = text_features / text_features.norm(dim=-1, keepdim=True)
        
        return text_features.cpu().numpy()[0]
    
    def generate_tags(self, image_base64: str):
        """Generate descriptive tags for an image"""
        # Predefined categories
        categories = [
            "outdoor", "indoor", "person", "people", "animal", "dog", "cat",
            "nature", "city", "beach", "mountain", "sunset", "sunrise",
            "food", "building", "car", "tree", "flower", "sky", "water"
        ]
        
        # Get image embedding
        image_embedding = self.get_image_embedding(image_base64)
        
        # Get category embeddings
        category_embeddings = [self.get_text_embedding(cat) for cat in categories]
        
        # Calculate similarities
        similarities = [
            (cat, float(image_embedding @ emb))
            for cat, emb in zip(categories, category_embeddings)
        ]
        
        # Sort by similarity and return top 5
        similarities.sort(key=lambda x: x[1], reverse=True)
        return [cat for cat, _ in similarities[:5]]

# Global instance
ai_service = AIService()
```

### 3. Create `vector_store.py`

```python
import faiss
import numpy as np
import pickle
from pathlib import Path

class VectorStore:
    def __init__(self, dimension=512, index_path="faiss_index"):
        self.dimension = dimension
        self.index_path = Path(index_path)
        self.index_path.mkdir(exist_ok=True)
        
        # Initialize FAISS index
        self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        self.photo_ids = []
        
        # Load existing index if available
        self.load()
    
    def add(self, photo_id: str, embedding: np.ndarray):
        """Add a photo embedding to the index"""
        # Normalize embedding
        embedding = embedding / np.linalg.norm(embedding)
        embedding = embedding.reshape(1, -1).astype('float32')
        
        # Add to index
        self.index.add(embedding)
        self.photo_ids.append(photo_id)
        
        # Save index
        self.save()
    
    def search(self, query_embedding: np.ndarray, k=20):
        """Search for similar photos"""
        # Normalize query
        query_embedding = query_embedding / np.linalg.norm(query_embedding)
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        
        # Search
        distances, indices = self.index.search(query_embedding, k)
        
        # Return results
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.photo_ids):
                results.append({
                    "photo_id": self.photo_ids[idx],
                    "similarity": float(dist)
                })
        
        return results
    
    def save(self):
        """Save index to disk"""
        faiss.write_index(self.index, str(self.index_path / "index.faiss"))
        with open(self.index_path / "photo_ids.pkl", "wb") as f:
            pickle.dump(self.photo_ids, f)
    
    def load(self):
        """Load index from disk"""
        index_file = self.index_path / "index.faiss"
        ids_file = self.index_path / "photo_ids.pkl"
        
        if index_file.exists() and ids_file.exists():
            self.index = faiss.read_index(str(index_file))
            with open(ids_file, "rb") as f:
                self.photo_ids = pickle.load(f)

# Global instance
vector_store = VectorStore()
```

### 4. Create `main.py`

```python
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime

from ai_service import ai_service
from vector_store import vector_store

app = FastAPI(title="Photo Finder AI API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models (same as mock server)
class PhotoUploadRequest(BaseModel):
    user_id: str
    photo_id: str
    image_base64: str
    metadata: dict

class SearchRequest(BaseModel):
    user_id: str
    query: str
    limit: int = 20

# Upload endpoint with AI
@app.post("/api/photos/upload")
async def upload_photo(request: PhotoUploadRequest):
    try:
        # Generate embedding
        embedding = ai_service.get_image_embedding(request.image_base64)
        
        # Generate tags
        tags = ai_service.generate_tags(request.image_base64)
        
        # Store in vector database
        vector_store.add(request.photo_id, embedding)
        
        embedding_id = str(uuid.uuid4())
        
        return {
            "success": True,
            "data": {
                "photo_id": request.photo_id,
                "embedding_id": embedding_id,
                "tags": tags,
                "status": "indexed",
                "message": "Photo indexed successfully"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Search endpoint with AI
@app.post("/api/search")
async def search(request: SearchRequest):
    try:
        start_time = datetime.now()
        
        # Generate text embedding
        query_embedding = ai_service.get_text_embedding(request.query)
        
        # Search vector database
        results = vector_store.search(query_embedding, k=request.limit)
        
        # Format results
        search_results = []
        for result in results:
            search_results.append({
                "photo_id": result["photo_id"],
                "similarity_score": result["similarity"],
                "confidence_percentage": int(result["similarity"] * 100),
                "thumbnail_url": None,  # Set based on your storage
                "timestamp": int(datetime.now().timestamp()),
                "tags": []  # Retrieve from database
            })
        
        duration = int((datetime.now() - start_time).total_seconds() * 1000)
        
        return {
            "success": True,
            "data": {
                "query": request.query,
                "result_count": len(search_results),
                "search_duration_ms": duration,
                "results": search_results
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {
        "message": "Photo Finder AI API",
        "status": "running",
        "model": "CLIP-ViT-B/32"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### 5. Run AI Server

```bash
# Install dependencies
pip install -r requirements.txt

# Download CLIP model (first run will download ~600MB)
python -c "from transformers import CLIPModel; CLIPModel.from_pretrained('openai/clip-vit-base-patch32')"

# Run server
python main.py
```

### 6. Test AI Server

```bash
# Test root
curl http://localhost:8000

# Test search (after uploading photos)
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"user_id":"test","query":"dog at park","limit":10}'
```

---

## Docker Setup (Optional)

### Create `Dockerfile`

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Create `docker-compose.yml`

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./faiss_index:/app/faiss_index
    environment:
      - PYTHONUNBUFFERED=1
```

### Run with Docker

```bash
docker-compose up --build
```

---

## Connecting Android App to Backend

### For Emulator

In `Constants.kt`:
```kotlin
const val BASE_URL = "http://10.0.2.2:8000/"
```

### For Physical Device

1. Get your computer's IP address:
   - Windows: `ipconfig` (look for IPv4)
   - Mac/Linux: `ifconfig` or `ip addr`

2. Update `Constants.kt`:
```kotlin
const val BASE_URL = "http://192.168.1.XXX:8000/"  // Your computer's IP
```

3. Ensure phone and computer are on same WiFi network

---

## Next Steps

1. Choose Mock Server (quick) or AI Server (full features)
2. Start the server
3. Run Android app
4. Test photo upload and search
5. Monitor server logs for debugging

---

For production deployment, consider:
- Use PostgreSQL for persistent storage
- Add authentication and security
- Deploy on AWS/GCP/Azure
- Use managed vector database (Pinecone, Weaviate)
- Add rate limiting and caching
- Set up monitoring and logging
