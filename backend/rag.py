from .embeddings import get_embeddings


class SimpleVectorStore:
    def __init__(self, documents):
        self.documents = documents

    def similarity_search(self, query, k=3):
        return self.documents[:k]


def create_vector_store(documents):
    """Create a lightweight vector store from uploaded documents."""
    if not documents:
        return SimpleVectorStore([])

    try:
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        from langchain.schema import Document
        from langchain_community.vectorstores import FAISS

        embeddings = get_embeddings()
        docs = [Document(page_content=text, metadata={"source": f"doc_{i}"}) for i, text in enumerate(documents)]
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        chunks = splitter.split_documents(docs)
        return FAISS.from_documents(chunks, embeddings)
    except Exception:
        return SimpleVectorStore(documents)


def search_documents(vectorstore, query, k=3):
    if hasattr(vectorstore, "similarity_search"):
        return vectorstore.similarity_search(query, k=k)
    return []


def save_index(vectorstore, path="./faiss_index"):
    if hasattr(vectorstore, "save_local"):
        vectorstore.save_local(path)
    return path


def load_index(path="./faiss_index"):
    embeddings = get_embeddings()
    try:
        from langchain_community.vectorstores import FAISS

        return FAISS.load_local(path, embeddings, allow_dangerous_deserialization=True)
    except Exception:
        return SimpleVectorStore([])
