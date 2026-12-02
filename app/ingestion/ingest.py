
import json
from pathlib import Path
from datetime import date

from app.ingestion.document_loader import load_document


# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]
CORPUS_DIR = BASE_DIR / "data" / "corpus"
MANIFEST_PATH = BASE_DIR / "data" / "manifest.json"


def load_manifest() -> list:
    """Load document metadata from manifest.json."""

    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    if not isinstance(manifest, list):
        raise ValueError("Expected manifest.json to contain a list")

    return manifest


def ingest_documents() -> list:
    """Load all documents and attach their metadata."""

    manifest = load_manifest()
    documents = []

    today = date.today()

    for metadata in manifest:

        file_name = metadata["file"]
        file_path = CORPUS_DIR / file_name

        if not file_path.is_file():
            print(f"WARNING: Document not found: {file_name}")
            continue

        effective_date = date.fromisoformat(
            metadata["effective_date"]
        )

        # Do not ingest policies that are not effective yet.
        if effective_date > today:
            print(f"Skipping future document: {file_name}")
            continue

        print(f"Processing: {file_name}")

        content = load_document(file_path)

        if not content.strip():
            print(f"WARNING: No text extracted: {file_name}")
            continue

        documents.append({
            "doc_id": metadata["doc_id"],
            "file": file_name,
            "title": metadata["title"],
            "doc_type": metadata["doc_type"],
            "regions": metadata["regions"],
            "effective_date": metadata["effective_date"],
            "access_level": metadata["access_level"],
            "content": content
        })

    print("\nDocument ingestion completed.")
    print(f"Documents loaded: {len(documents)}")

    return documents


if __name__ == "__main__":
    documents = ingest_documents()

    print("\nFirst document preview:")

    if documents:
        first = documents[0]
        print("Document ID:", first["doc_id"])
        print("Title:", first["title"])
        print("Content:", first["content"][:300])
