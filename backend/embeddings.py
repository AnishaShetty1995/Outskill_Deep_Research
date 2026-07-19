from .config import get_config


class FallbackEmbeddings:
    def embed_query(self, text):
        return [float(len(text))]

    def embed_documents(self, documents):
        return [[float(len(doc))] for doc in documents]


def get_embeddings():
    """Return embeddings provider or a simple fallback."""
    config = get_config()
    try:
        from langchain_huggingface import HuggingFaceEmbeddings
    except Exception:  # pragma: no cover - dependency may be missing
        return FallbackEmbeddings()

    return HuggingFaceEmbeddings(
        model_name=config.embedding_model,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
