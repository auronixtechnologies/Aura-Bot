import asyncio
from typing import List
from sentence_transformers import SentenceTransformer

class EmbeddingService:
    _model = None

    @classmethod
    def get_model(cls) -> SentenceTransformer:
        if cls._model is None:
            print("[EmbeddingService] Initializing SentenceTransformer with model 'all-MiniLM-L6-v2'...")
            cls._model = SentenceTransformer('all-MiniLM-L6-v2')
            print("[EmbeddingService] Model loaded successfully.")
        return cls._model

    @classmethod
    async def generate_embedding(cls, text: str) -> List[float]:
        """
        Generate a normalized 384-dimension embedding for the given text
        using sentence-transformers/all-MiniLM-L6-v2.
        """
        if not text.strip():
            return [0.0] * 384

        loop = asyncio.get_event_loop()

        def _call_encode():
            model = cls.get_model()
            # encode produces L2-normalized vector when normalize_embeddings=True
            emb = model.encode(text, normalize_embeddings=True)
            return emb.tolist()

        try:
            return await loop.run_in_executor(None, _call_encode)
        except Exception as e:
            print(f"[EmbeddingService] Failed to generate embedding. Error: {str(e)}")
            raise e
