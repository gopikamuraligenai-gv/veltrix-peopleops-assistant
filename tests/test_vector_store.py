
from app.ingestion.ingest import ingest_documents
from app.rag.chunking import chunk_documents
from app.rag.vector_store import store_chunks, search_chunks


print("Loading documents...")
documents = ingest_documents()

print("\nCreating chunks...")
chunks = chunk_documents(documents)

print("\nStoring vectors...")
total = store_chunks(chunks)

print("Total stored chunks:", total)

print("\nTesting semantic search...")
results = search_chunks(
    "How many days can employees work from home?",
    n_results=3
)

for result in results:
    print("\nDocument:", result["metadata"]["title"])
    print("Distance:", result["distance"])
    print("Content:", result["content"][:300])
