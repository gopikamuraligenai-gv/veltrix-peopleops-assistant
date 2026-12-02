
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions


BASE_DIR = Path(__file__).resolve().parents[2]
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

embedding_function = (
    embedding_functions.DefaultEmbeddingFunction()
)

collection = client.get_or_create_collection(
    name="veltrix_hr_documents",
    embedding_function=embedding_function,
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(chunks: list) -> int:
    """Store document chunks with searchable security metadata."""

    if not chunks:
        return 0

    batch_size = 100

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]

        ids = [chunk["chunk_id"] for chunk in batch]
        texts = [chunk["content"] for chunk in batch]

        metadatas = []

        for chunk in batch:
            regions = chunk["regions"]

            metadata = {
                "doc_id": chunk["doc_id"],
                "title": chunk["title"],
                "doc_type": chunk["doc_type"],
                "regions": ",".join(regions),
                "effective_date": chunk["effective_date"],
                "access_level": chunk["access_level"],
                "token_count": chunk["token_count"],
                "region_GLOBAL": "GLOBAL" in regions,
                "region_IN": "IN" in regions,
                "region_US": "US" in regions,
                "region_DE": "DE" in regions
            }

            metadatas.append(metadata)

        collection.upsert(
            ids=ids,
            documents=texts,
            metadatas=metadatas
        )

    return collection.count()


def search_chunks(
    query: str,
    n_results: int = 5
) -> list:
    """Basic semantic search. Secure filtering comes next."""

    if not query.strip() or collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count())
    )

    matched_chunks = []

    for index, content in enumerate(results["documents"][0]):
        matched_chunks.append({
            "content": content,
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return matched_chunks
