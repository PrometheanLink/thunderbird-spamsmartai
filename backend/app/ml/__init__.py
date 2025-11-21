"""
Machine Learning Module
Handles AI/ML operations: LLM classification, embeddings, pattern matching
"""

from app.ml.ollama_client import OllamaClient
from app.ml.embedding_generator import EmbeddingGenerator

__all__ = ["OllamaClient", "EmbeddingGenerator"]
