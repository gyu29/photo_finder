import torch
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import io
import base64
import numpy as np
from typing import List, Tuple
import logging
from pathlib import Path
from app.config import settings

logger = logging.getLogger(__name__)


class AIService:
    """
    Service for generating image and text embeddings using CLIP model.
    """
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() and settings.USE_GPU else "cpu"
        self.model_name = settings.MODEL_NAME
        self.dimension = settings.EMBEDDING_DIMENSION
        
        logger.info(f"Initializing AI Service on device: {self.device}")
        logger.info(f"Loading model: {self.model_name}")
        
        # Create cache directory
        cache_dir = Path(settings.MODEL_CACHE_DIR)
        cache_dir.mkdir(exist_ok=True, parents=True)
        
        try:
            # Load model and processor
            self.model = CLIPModel.from_pretrained(
                self.model_name,
                cache_dir=str(cache_dir)
            )
            self.processor = CLIPProcessor.from_pretrained(
                self.model_name,
                cache_dir=str(cache_dir)
            )
            
            # Move model to device
            self.model.to(self.device)
            self.model.eval()  # Set to evaluation mode
            
            logger.info("AI Service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize AI Service: {e}")
            raise
    
    def decode_base64_image(self, image_base64: str) -> Image.Image:
        """
        Decode base64 string to PIL Image.
        
        Args:
            image_base64: Base64 encoded image string
            
        Returns:
            PIL Image object
        """
        try:
            # Remove data URL prefix if present
            if ',' in image_base64:
                image_base64 = image_base64.split(',')[1]
            
            image_data = base64.b64decode(image_base64)
            image = Image.open(io.BytesIO(image_data)).convert("RGB")
            return image
        except Exception as e:
            logger.error(f"Failed to decode image: {e}")
            raise ValueError(f"Invalid image data: {e}")
    
    def get_image_embedding(self, image_base64: str) -> np.ndarray:
        """
        Generate embedding vector for an image.
        
        Args:
            image_base64: Base64 encoded image string
            
        Returns:
            Normalized embedding vector as numpy array
        """
        try:
            # Decode image
            image = self.decode_base64_image(image_base64)
            
            # Process image
            inputs = self.processor(
                images=image,
                return_tensors="pt"
            ).to(self.device)
            
            # Generate embedding
            with torch.no_grad():
                image_features = self.model.get_image_features(**inputs)
            
            # Normalize
            image_features = image_features / image_features.norm(dim=-1, keepdim=True)
            
            # Convert to numpy
            embedding = image_features.cpu().numpy()[0]
            
            return embedding
            
        except Exception as e:
            logger.error(f"Failed to generate image embedding: {e}")
            raise
    
    def get_text_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding vector for text.
        
        Args:
            text: Text query string
            
        Returns:
            Normalized embedding vector as numpy array
        """
        try:
            # Process text
            inputs = self.processor(
                text=text,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=77  # CLIP's max length
            ).to(self.device)
            
            # Generate embedding
            with torch.no_grad():
                text_features = self.model.get_text_features(**inputs)
            
            # Normalize
            text_features = text_features / text_features.norm(dim=-1, keepdim=True)
            
            # Convert to numpy
            embedding = text_features.cpu().numpy()[0]
            
            return embedding
            
        except Exception as e:
            logger.error(f"Failed to generate text embedding: {e}")
            raise
    
    def generate_tags(self, image_base64: str, num_tags: int = 5) -> List[str]:
        """
        Generate descriptive tags for an image using zero-shot classification.
        
        Args:
            image_base64: Base64 encoded image string
            num_tags: Number of tags to generate
            
        Returns:
            List of tags sorted by relevance
        """
        try:
            # Predefined categories for classification
            categories = [
                # People & Animals
                "person", "people", "group", "family", "friends",
                "dog", "cat", "pet", "animal", "bird",
                
                # Locations
                "outdoor", "indoor", "nature", "city", "urban",
                "beach", "mountain", "forest", "park", "garden",
                "building", "house", "street", "room",
                
                # Activities
                "travel", "vacation", "party", "celebration", "event",
                "sports", "exercise", "food", "meal", "cooking",
                "work", "study", "meeting",
                
                # Time & Weather
                "sunset", "sunrise", "night", "day", "evening",
                "sunny", "cloudy", "rain", "snow",
                
                # Objects
                "car", "vehicle", "tree", "flower", "water",
                "sky", "cloud", "landscape", "portrait",
                "selfie", "group photo"
            ]
            
            # Get image embedding
            image_embedding = self.get_image_embedding(image_base64)
            
            # Get text embeddings for all categories
            category_embeddings = []
            for category in categories:
                category_embedding = self.get_text_embedding(category)
                category_embeddings.append(category_embedding)
            
            category_embeddings = np.array(category_embeddings)
            
            # Calculate similarities (cosine similarity via dot product)
            similarities = image_embedding @ category_embeddings.T
            
            # Get top N categories
            top_indices = np.argsort(similarities)[-num_tags:][::-1]
            tags = [categories[i] for i in top_indices]
            
            return tags
            
        except Exception as e:
            logger.error(f"Failed to generate tags: {e}")
            # Return empty list on error
            return []
    
    def batch_get_image_embeddings(self, images_base64: List[str]) -> List[np.ndarray]:
        """
        Generate embeddings for multiple images efficiently.
        
        Args:
            images_base64: List of base64 encoded image strings
            
        Returns:
            List of embedding vectors
        """
        try:
            embeddings = []
            
            # Process in batches
            batch_size = 8
            for i in range(0, len(images_base64), batch_size):
                batch = images_base64[i:i + batch_size]
                
                # Decode all images in batch
                images = [self.decode_base64_image(img) for img in batch]
                
                # Process batch
                inputs = self.processor(
                    images=images,
                    return_tensors="pt"
                ).to(self.device)
                
                # Generate embeddings
                with torch.no_grad():
                    image_features = self.model.get_image_features(**inputs)
                
                # Normalize
                image_features = image_features / image_features.norm(dim=-1, keepdim=True)
                
                # Convert to numpy
                batch_embeddings = image_features.cpu().numpy()
                embeddings.extend(batch_embeddings)
            
            return embeddings
            
        except Exception as e:
            logger.error(f"Failed to generate batch embeddings: {e}")
            raise
    
    def calculate_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score between 0 and 1
        """
        # Normalize if not already normalized
        embedding1 = embedding1 / np.linalg.norm(embedding1)
        embedding2 = embedding2 / np.linalg.norm(embedding2)
        
        # Calculate cosine similarity
        similarity = float(np.dot(embedding1, embedding2))
        
        # Convert to 0-1 range
        similarity = (similarity + 1) / 2
        
        return similarity


# Global instance
_ai_service = None


def get_ai_service() -> AIService:
    """
    Get or create the global AI service instance.
    
    Returns:
        AIService instance
    """
    global _ai_service
    if _ai_service is None:
        _ai_service = AIService()
    return _ai_service
