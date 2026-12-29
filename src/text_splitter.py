from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.document_loader import load_folder


def split_documents(docs, chunk_size=800, chunk_overlap=100):
    """Cut long documents into smaller overlapping chunks."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return splitter.split_documents(docs)


if __name__ == "__main__":
    documents = load_folder("data")
    chunks = split_documents(documents)
    print(f"Loaded {len(documents)} documents and made {len(chunks)} chunks")
    if chunks:
        print(chunks[0].metadata)
        print(chunks[0].page_content[:200])