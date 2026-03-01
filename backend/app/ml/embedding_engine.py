"""
Embedding generation using sentence-transformers (all-MiniLM-L6-v2).
- Model is loaded ONCE globally at first use to avoid reload on every request.
- Batched encoding for multiple texts; single-text wrapper for convenience.
"""
from typing import List

import numpy as np

from app.config import get_settings
from app.utils.exceptions import EmbeddingError

# Single global model instance; loaded lazily in get_model()
_model = None


def get_model():
    """
    Load sentence-transformers model once globally.
    Optimize: Load at app startup (e.g. lifespan) so first request doesn't pay cold cost.
    """
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        model_name = get_settings().embedding_model_name
        try:
            _model = SentenceTransformer(model_name)
        except Exception as e:
            raise EmbeddingError(f"Failed to load embedding model '{model_name}': {e}") from e
    return _model


def encode(texts: List[str], batch_size: int | None = None) -> np.ndarray:
    """
    Encode texts to fixed-size vectors.

    Why all-MiniLM-L6-v2:
    - Good quality/speed/size tradeoff for semantic similarity.
    - 384 dims, ~80MB, CPU-friendly; no GPU required.
    - sentence-transformers recommended for semantic similarity (not raw BERT).
    - Avoids large LLMs; deterministic, fast, deployable on modest hardware.

    Args:
        texts: List of strings (e.g. skill phrases or full sentences).
        batch_size: Override config batch size if needed.

    Returns:
        numpy array of shape (len(texts), 384).
    """
    if not texts:
        raise EmbeddingError("Cannot encode empty list of texts")
    settings = get_settings()
    size = batch_size or settings.max_embedding_batch_size
    
    if settings.huggingface_api_key:
        try:
            import requests
            api_url = f"https://router.huggingface.co/hf-inference/models/{settings.embedding_model_name}/pipeline/feature-extraction"
            headers = {"Authorization": f"Bearer {settings.huggingface_api_key}"}
            response = requests.post(
                api_url, 
                headers=headers, 
                json={"inputs": texts, "options": {"wait_for_model": True}},
                timeout=8
            )
            if response.status_code == 200:
                embeddings = response.json()
                
                # The pipeline/feature-extraction endpoint returns a list of embeddings.
                arr = np.asarray(embeddings, dtype=np.float32)
                
                # Check if it returned a 3D array (e.g., token-level embeddings) and we need to pool
                if arr.ndim == 3:
                    # Simple mean pooling over tokens if list of lists of lists
                    arr = np.mean(arr, axis=1)
                
                return arr
            else:
                print(f"HF API Failed with {response.status_code}. Falling back to local model.")
        except requests.exceptions.Timeout:
            print("HF API timed out after 8 seconds. Falling back to local model.")
        except Exception as e:
            print(f"HF API Exception: {e}. Falling back to local model.")

    model = get_model()
    try:
        embeddings = model.encode(
            texts,
            batch_size=size,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
    except Exception as e:
        raise EmbeddingError(f"Encode failed: {e}") from e
    return np.asarray(embeddings, dtype=np.float32)


def encode_single(text: str) -> np.ndarray:
    """Encode one string; returns shape (384,)."""
    arr = encode([text])
    return arr[0]
