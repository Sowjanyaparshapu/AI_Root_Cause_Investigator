from pathlib import Path

from docx import Document as DocxFile
from langchain_core.documents import Document
from pypdf import PdfReader

SUPPORTED = {".txt", ".log", ".pdf", ".docx"}


def load_file(path):
    """Read one file and return a list of Documents with source details."""
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix in {".txt", ".log"}:
        pages = [(path.read_text(encoding="utf-8", errors="ignore"), None)]
    elif suffix == ".pdf":
        reader = PdfReader(path)
        pages = [(page.extract_text() or "", n) for n, page in enumerate(reader.pages, start=1)]
    elif suffix == ".docx":
        pages = [("\n".join(p.text for p in DocxFile(str(path)).paragraphs), None)]
    else:
        raise ValueError(f"Unsupported file type: {path.name}")

    docs = []
    for text, page in pages:
        if text.strip():
            metadata = {"source": path.name, "category": path.parent.name}
            if page:
                metadata["page"] = page
            docs.append(Document(page_content=text.strip(), metadata=metadata))
    return docs


def load_folder(folder="data"):
    """Load every supported file inside the folder and its subfolders."""
    docs = []
    for path in sorted(Path(folder).rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED:
            try:
                docs.extend(load_file(path))
            except Exception as error:
                print(f"Could not read {path.name}: {error}")
    return docs