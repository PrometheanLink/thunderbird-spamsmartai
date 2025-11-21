"""
Embedding Generator
Generates semantic embeddings for emails using Sentence-BERT
"""

import pickle
import logging
from typing import Optional, List
import numpy as np
from sentence_transformers import SentenceTransformer

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """
    Generate semantic embeddings for email content

    Uses Sentence-BERT (all-MiniLM-L6-v2) for fast, quality embeddings
    - 384-dimensional vectors
    - ~50ms generation time
    - Good for semantic similarity matching
    """

    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.embedding_model
        self._model: Optional[SentenceTransformer] = None
        self._dimension: Optional[int] = None

    def _load_model(self):
        """Lazy load the model (only when first needed)"""
        if self._model is None:
            logger.info(f"Loading embedding model: {self.model_name}")
            try:
                self._model = SentenceTransformer(self.model_name)
                # Get embedding dimension
                test_embedding = self._model.encode("test", convert_to_numpy=True)
                self._dimension = len(test_embedding)
                logger.info(f"Embedding model loaded. Dimension: {self._dimension}")
            except Exception as e:
                logger.error(f"Failed to load embedding model: {e}")
                raise

    @property
    def dimension(self) -> int:
        """Get embedding dimension"""
        if self._dimension is None:
            self._load_model()
        return self._dimension

    def generate_embedding(
        self,
        subject: str = "",
        body: str = "",
        max_length: int = 512
    ) -> Optional[bytes]:
        """
        Generate embedding from email content

        Args:
            subject: Email subject
            body: Email body (plain text)
            max_length: Maximum text length (tokens will be truncated)

        Returns:
            Pickled numpy array as bytes, or None if failed
        """
        try:
            # Ensure model is loaded
            self._load_model()

            # Combine subject and body with emphasis on subject
            text = f"{subject}\n\n{body}"

            # Truncate if too long (model has token limits)
            if len(text) > max_length * 4:  # Rough char-to-token ratio
                text = text[:max_length * 4]

            # Generate embedding
            embedding = self._model.encode(
                text,
                convert_to_numpy=True,
                show_progress_bar=False
            )

            # Convert to bytes for database storage
            embedding_bytes = pickle.dumps(embedding)

            logger.debug(f"Generated embedding: {len(embedding)} dims, {len(embedding_bytes)} bytes")

            return embedding_bytes

        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            return None

    def similarity(self, embedding1: bytes, embedding2: bytes) -> Optional[float]:
        """
        Calculate cosine similarity between two embeddings

        Args:
            embedding1: Pickled numpy array
            embedding2: Pickled numpy array

        Returns:
            Similarity score (0.0-1.0), or None if failed
        """
        try:
            vec1 = pickle.loads(embedding1)
            vec2 = pickle.loads(embedding2)

            # Cosine similarity
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)

            if norm1 == 0 or norm2 == 0:
                return 0.0

            similarity = dot_product / (norm1 * norm2)

            # Convert to 0-1 range (cosine similarity is -1 to 1)
            similarity = (similarity + 1) / 2

            return float(similarity)

        except Exception as e:
            logger.error(f"Similarity calculation failed: {e}")
            return None

    def find_similar_embeddings(
        self,
        query_embedding: bytes,
        candidate_embeddings: List[tuple],
        top_k: int = 5,
        min_similarity: float = 0.6
    ) -> List[tuple]:
        """
        Find most similar embeddings from a list

        Args:
            query_embedding: The embedding to compare against
            candidate_embeddings: List of (id, embedding_bytes) tuples
            top_k: Number of top results to return
            min_similarity: Minimum similarity threshold

        Returns:
            List of (id, similarity_score) tuples, sorted by similarity desc
        """
        try:
            query_vec = pickle.loads(query_embedding)
            similarities = []

            for candidate_id, candidate_embedding in candidate_embeddings:
                try:
                    candidate_vec = pickle.loads(candidate_embedding)

                    # Cosine similarity
                    dot_product = np.dot(query_vec, candidate_vec)
                    norm1 = np.linalg.norm(query_vec)
                    norm2 = np.linalg.norm(candidate_vec)

                    if norm1 > 0 and norm2 > 0:
                        similarity = dot_product / (norm1 * norm2)
                        # Convert to 0-1 range
                        similarity = (similarity + 1) / 2

                        if similarity >= min_similarity:
                            similarities.append((candidate_id, float(similarity)))

                except Exception as e:
                    logger.warning(f"Failed to compare embedding {candidate_id}: {e}")
                    continue

            # Sort by similarity descending
            similarities.sort(key=lambda x: x[1], reverse=True)

            # Return top k
            return similarities[:top_k]

        except Exception as e:
            logger.error(f"Similar embeddings search failed: {e}")
            return []

    async def __aenter__(self):
        """Context manager entry"""
        self._load_model()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        # Model cleanup if needed
        pass
