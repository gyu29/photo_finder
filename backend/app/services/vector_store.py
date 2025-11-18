import faiss
import numpy as np
import pickle
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class VectorStore:
    """
    FAISS-based vector store for similarity search.
    """
    
    def __init__(self):
        self.dimension = settings.EMBEDDING_DIMENSION
        self.index_path = Path(settings.FAISS_INDEX_PATH)
        self.index_path.mkdir(exist_ok=True, parents=True)
        
        self.index_file = self.index_path / "index.faiss"
        self.metadata_file = self.index_path / "metadata.pkl"
        
        # Initialize index
        if settings.FAISS_INDEX_TYPE == "Flat":
            # IndexFlatIP for inner product (cosine similarity after normalization)
            self.index = faiss.IndexFlatIP(self.dimension)
        elif settings.FAISS_INDEX_TYPE == "IVF":
            # More efficient for large datasets
            quantizer = faiss.IndexFlatIP(self.dimension)
            self.index = faiss.IndexIVFFlat(quantizer, self.dimension, 100)
        else:
            self.index = faiss.IndexFlatIP(self.dimension)
        
        # Metadata storage: maps index position to photo_id
        self.photo_ids: List[str] = []
        self.id_to_index: Dict[str, int] = {}
        
        # Load existing index if available
        self.load()
        
        logger.info(f"Vector store initialized with {self.index.ntotal} vectors")
    
    def add(self, photo_id: str, embedding: np.ndarray) -> None:
        """
        Add a photo embedding to the index.
        
        Args:
            photo_id: Unique photo identifier
            embedding: Normalized embedding vector
        """
        try:
            # Ensure embedding is the right shape and type
            embedding = np.array(embedding, dtype='float32')
            if embedding.ndim == 1:
                embedding = embedding.reshape(1, -1)
            
            # Normalize embedding (FAISS uses inner product)
            embedding = embedding / np.linalg.norm(embedding, axis=1, keepdims=True)
            
            # Check if photo already exists
            if photo_id in self.id_to_index:
                logger.warning(f"Photo {photo_id} already in index, skipping")
                return
            
            # Add to FAISS index
            self.index.add(embedding)
            
            # Store metadata
            index_position = len(self.photo_ids)
            self.photo_ids.append(photo_id)
            self.id_to_index[photo_id] = index_position
            
            logger.debug(f"Added photo {photo_id} at index {index_position}")
            
        except Exception as e:
            logger.error(f"Failed to add photo {photo_id} to index: {e}")
            raise
    
    def add_batch(self, photo_ids: List[str], embeddings: np.ndarray) -> None:
        """
        Add multiple photo embeddings to the index efficiently.
        
        Args:
            photo_ids: List of unique photo identifiers
            embeddings: Array of normalized embedding vectors (N x D)
        """
        try:
            # Ensure embeddings are the right shape and type
            embeddings = np.array(embeddings, dtype='float32')
            if embeddings.ndim == 1:
                embeddings = embeddings.reshape(1, -1)
            
            # Normalize embeddings
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            embeddings = embeddings / norms
            
            # Filter out duplicates
            new_ids = []
            new_embeddings = []
            for photo_id, embedding in zip(photo_ids, embeddings):
                if photo_id not in self.id_to_index:
                    new_ids.append(photo_id)
                    new_embeddings.append(embedding)
            
            if not new_ids:
                logger.info("All photos already in index")
                return
            
            new_embeddings = np.array(new_embeddings, dtype='float32')
            
            # Add to FAISS index
            self.index.add(new_embeddings)
            
            # Store metadata
            start_index = len(self.photo_ids)
            for i, photo_id in enumerate(new_ids):
                index_position = start_index + i
                self.photo_ids.append(photo_id)
                self.id_to_index[photo_id] = index_position
            
            logger.info(f"Added {len(new_ids)} photos to index")
            
        except Exception as e:
            logger.error(f"Failed to add batch to index: {e}")
            raise
    
    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 20,
        user_photo_ids: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Search for similar photos.
        
        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
            user_photo_ids: Optional list of photo IDs to filter by (for user-specific search)
            
        Returns:
            List of dicts with photo_id and similarity score
        """
        try:
            if self.index.ntotal == 0:
                logger.warning("Index is empty")
                return []
            
            # Ensure query embedding is the right shape and type
            query_embedding = np.array(query_embedding, dtype='float32')
            if query_embedding.ndim == 1:
                query_embedding = query_embedding.reshape(1, -1)
            
            # Normalize query
            query_embedding = query_embedding / np.linalg.norm(query_embedding)
            
            # Determine search size
            search_k = k * 2 if user_photo_ids else k
            search_k = min(search_k, self.index.ntotal)
            
            # Search
            distances, indices = self.index.search(query_embedding, search_k)
            
            # Process results
            results = []
            for dist, idx in zip(distances[0], indices[0]):
                if idx < len(self.photo_ids):
                    photo_id = self.photo_ids[idx]
                    
                    # Filter by user if specified
                    if user_photo_ids and photo_id not in user_photo_ids:
                        continue
                    
                    # Convert inner product to similarity score (0-1)
                    similarity = float((dist + 1) / 2)
                    
                    results.append({
                        "photo_id": photo_id,
                        "similarity": similarity
                    })
                    
                    if len(results) >= k:
                        break
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to search index: {e}")
            raise
    
    def remove(self, photo_id: str) -> bool:
        """
        Remove a photo from the index.
        Note: FAISS doesn't support efficient removal, so we mark as deleted.
        
        Args:
            photo_id: Photo identifier to remove
            
        Returns:
            True if removed, False if not found
        """
        if photo_id not in self.id_to_index:
            logger.warning(f"Photo {photo_id} not found in index")
            return False
        
        # Mark as removed (we'll rebuild index on save if needed)
        index_position = self.id_to_index[photo_id]
        self.photo_ids[index_position] = None  # Mark as deleted
        del self.id_to_index[photo_id]
        
        logger.info(f"Removed photo {photo_id} from index")
        return True
    
    def save(self) -> None:
        """Save index and metadata to disk."""
        try:
            # Clean up deleted entries before saving
            self._cleanup_deleted()
            
            # Save FAISS index
            faiss.write_index(self.index, str(self.index_file))
            
            # Save metadata
            metadata = {
                'photo_ids': self.photo_ids,
                'id_to_index': self.id_to_index
            }
            with open(self.metadata_file, 'wb') as f:
                pickle.dump(metadata, f)
            
            logger.info(f"Saved index with {self.index.ntotal} vectors")
            
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
            raise
    
    def load(self) -> None:
        """Load index and metadata from disk."""
        try:
            if self.index_file.exists() and self.metadata_file.exists():
                # Load FAISS index
                self.index = faiss.read_index(str(self.index_file))
                
                # Load metadata
                with open(self.metadata_file, 'rb') as f:
                    metadata = pickle.load(f)
                
                self.photo_ids = metadata['photo_ids']
                self.id_to_index = metadata['id_to_index']
                
                logger.info(f"Loaded index with {self.index.ntotal} vectors")
            else:
                logger.info("No existing index found, starting fresh")
                
        except Exception as e:
            logger.error(f"Failed to load index: {e}")
            # Start fresh on error
            self.photo_ids = []
            self.id_to_index = {}
    
    def _cleanup_deleted(self) -> None:
        """Remove deleted entries and rebuild index."""
        # Filter out None entries
        valid_ids = [(i, pid) for i, pid in enumerate(self.photo_ids) if pid is not None]
        
        if len(valid_ids) == len(self.photo_ids):
            return  # No cleanup needed
        
        logger.info(f"Cleaning up {len(self.photo_ids) - len(valid_ids)} deleted entries")
        
        # Get embeddings for valid entries
        valid_indices = [i for i, _ in valid_ids]
        valid_photo_ids = [pid for _, pid in valid_ids]
        
        if valid_indices:
            # Rebuild index with valid entries only
            embeddings = np.array([
                self.index.reconstruct(int(i)) for i in valid_indices
            ], dtype='float32')
            
            # Create new index
            self.index = faiss.IndexFlatIP(self.dimension)
            self.index.add(embeddings)
            
            # Update metadata
            self.photo_ids = valid_photo_ids
            self.id_to_index = {pid: i for i, pid in enumerate(valid_photo_ids)}
    
    def get_stats(self) -> Dict:
        """Get index statistics."""
        return {
            "total_vectors": self.index.ntotal,
            "dimension": self.dimension,
            "photo_count": len([pid for pid in self.photo_ids if pid is not None])
        }


# Global instance
_vector_store = None


def get_vector_store() -> VectorStore:
    """
    Get or create the global vector store instance.
    
    Returns:
        VectorStore instance
    """
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
