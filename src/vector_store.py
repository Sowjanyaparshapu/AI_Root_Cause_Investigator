from langchain_community.vectorstores import FAISS

from src.document_loader import load_folder
from src.embeddings import get_embeddings
from src.text_splitter import split_documents

INDEX_PATH = "vector_db/faiss_index"


def build_index(folder="data"):
    """Read the documents, embed the chunks and save the FAISS index."""
    chunks = split_documents(load_folder(folder))
    if not chunks:
        raise ValueError("No documents found to index.")
    store = FAISS.from_documents(chunks, get_embeddings())
    store.save_local(INDEX_PATH)
    print(f"Saved {len(chunks)} chunks to {INDEX_PATH}")
    return store


def load_index():
    """Load the saved index. Only load index files that you created yourself."""
    return FAISS.load_local(INDEX_PATH, get_embeddings(), allow_dangerous_deserialization=True)


if __name__ == "__main__":
    store = build_index()
    query = "database connection timeout on product page"
    print(f"\nSearch: {query}")
    for doc, score in store.similarity_search_with_score(query, k=3):
        print(f"  {score:.3f}  {doc.metadata['source']}")