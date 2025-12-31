"""
GCP Vertex AI Embedding Service
Replaces OpenAI embeddings with GCP-native text-embedding-gecko
"""

from typing import List, Optional
import asyncio
from google.cloud import aiplatform
from vertexai.language_models import TextEmbeddingModel
import numpy as np
from functools import lru_cache
import logging

logger = logging.getLogger(__name__)


class VertexEmbeddingService:
    """Generate embeddings using Vertex AI text-embedding-gecko."""
    
    def __init__(
        self,
        project_id: str,
        location: str = "us-central1",
        model_name: str = "text-embedding-gecko@003"
    ):
        """
        Initialize Vertex AI Embedding Service.
        
        Args:
            project_id: GCP project ID
            location: GCP region (us-central1, europe-west1, etc.)
            model_name: Embedding model version
                - text-embedding-gecko@003 (768 dims, latest)
                - text-embedding-gecko@002 (768 dims)
                - text-multilingual-embedding-gecko@001 (768 dims, multilingual)
        """
        self.project_id = project_id
        self.location = location
        self.model_name = model_name
        self.dimension = 768  # text-embedding-gecko dimension
        
        # Initialize Vertex AI
        aiplatform.init(project=project_id, location=location)
        
        # Load model
        self.model = TextEmbeddingModel.from_pretrained(model_name)
        
        logger.info(f"Initialized Vertex AI Embeddings: {model_name} ({self.dimension}D)")
    
    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for single text.
        
        Args:
            text: Input text (max 3,072 tokens)
        
        Returns:
            List of 768 floats
        """
        # Vertex AI SDK is synchronous, run in executor
        loop = asyncio.get_event_loop()
        embedding = await loop.run_in_executor(
            None,
            self._generate_sync,
            text
        )
        return embedding
    
    def _generate_sync(self, text: str) -> List[float]:
        """Synchronous embedding generation."""
        # Truncate if too long (3,072 tokens ≈ 12,000 chars)
        if len(text) > 12000:
            text = text[:12000]
            logger.warning(f"Text truncated to 12,000 chars")
        
        embeddings = self.model.get_embeddings([text])
        return embeddings[0].values
    
    async def generate_embeddings_batch(
        self,
        texts: List[str],
        batch_size: int = 5
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts (batched for efficiency).
        
        Args:
            texts: List of input texts
            batch_size: Number of texts per API call (max 5 for Vertex AI)
        
        Returns:
            List of embeddings (each 768 floats)
        """
        all_embeddings = []
        
        # Process in batches of 5 (Vertex AI limit)
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            # Truncate long texts
            batch = [t[:12000] if len(t) > 12000 else t for t in batch]
            
            # Generate embeddings
            loop = asyncio.get_event_loop()
            embeddings = await loop.run_in_executor(
                None,
                self._generate_batch_sync,
                batch
            )
            all_embeddings.extend(embeddings)
        
        return all_embeddings
    
    def _generate_batch_sync(self, texts: List[str]) -> List[List[float]]:
        """Synchronous batch embedding generation."""
        embeddings = self.model.get_embeddings(texts)
        return [emb.values for emb in embeddings]
    
    def cosine_similarity(
        self,
        embedding1: List[float],
        embedding2: List[float]
    ) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding (768 floats)
            embedding2: Second embedding (768 floats)
        
        Returns:
            Similarity score (0.0 to 1.0)
        """
        a = np.array(embedding1)
        b = np.array(embedding2)
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    
    @lru_cache(maxsize=1000)
    def _cached_embedding(self, text: str) -> tuple:
        """Cache embeddings for frequently used texts."""
        embeddings = self.model.get_embeddings([text])
        return tuple(embeddings[0].values)
    
    async def generate_embedding_cached(self, text: str) -> List[float]:
        """Generate embedding with caching for repeated texts."""
        loop = asyncio.get_event_loop()
        embedding_tuple = await loop.run_in_executor(
            None,
            self._cached_embedding,
            text
        )
        return list(embedding_tuple)


class MultilingualEmbeddingService(VertexEmbeddingService):
    """Multilingual embedding service for international users."""
    
    def __init__(self, project_id: str, location: str = "us-central1"):
        super().__init__(
            project_id=project_id,
            location=location,
            model_name="text-multilingual-embedding-gecko@001"
        )


# ============================================================================
# COST COMPARISON
# ============================================================================

"""
Vertex AI Embeddings Pricing (as of Dec 2024):
- text-embedding-gecko@003: $0.025 per 1,000 characters
- text-multilingual-embedding-gecko: $0.025 per 1,000 characters

OpenAI Embeddings Pricing:
- text-embedding-3-small (1536D): $0.020 per 1M tokens (~$0.027 per 1M chars)
- text-embedding-3-large (3072D): $0.130 per 1M tokens

COST COMPARISON (1M characters):
- Vertex AI gecko: $25.00
- OpenAI 3-small: $27.00
- OpenAI 3-large: $130.00

VERDICT: Vertex AI is slightly cheaper and better integrated with GCP
"""


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

async def example_usage():
    """Example usage of Vertex AI Embedding Service."""
    
    # Initialize service
    service = VertexEmbeddingService(
        project_id="homerview-ai-prod",
        location="us-central1"
    )
    
    # Single embedding
    text = "How do I install kitchen cabinets?"
    embedding = await service.generate_embedding(text)
    print(f"Embedding dimension: {len(embedding)}")  # 768
    
    # Batch embeddings
    texts = [
        "Kitchen renovation tips",
        "Bathroom remodeling guide",
        "Living room design ideas"
    ]
    embeddings = await service.generate_embeddings_batch(texts)
    print(f"Generated {len(embeddings)} embeddings")
    
    # Similarity
    similarity = service.cosine_similarity(embeddings[0], embeddings[1])
    print(f"Similarity: {similarity:.3f}")


if __name__ == "__main__":
    asyncio.run(example_usage())

