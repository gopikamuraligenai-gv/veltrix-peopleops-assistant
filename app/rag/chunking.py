
import tiktoken


# Tokenizer configuration
ENCODING = tiktoken.get_encoding("cl100k_base")

CHUNK_SIZE = 500
CHUNK_OVERLAP = 80


def count_tokens(text: str) -> int:
    """Return the number of tokens in text."""
    return len(ENCODING.encode(text))


def split_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP
) -> list:
    """Split text into token-based chunks with overlap."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size")

    tokens = ENCODING.encode(text)

    chunks = []
    start = 0

    while start < len(tokens):

        end = min(start + chunk_size, len(tokens))

        chunk_tokens = tokens[start:end]
        chunk_text = ENCODING.decode(chunk_tokens)

        if chunk_text.strip():
            chunks.append(chunk_text)

        if end == len(tokens):
            break

        start = end - overlap

    return chunks


def chunk_documents(documents: list) -> list:
    """Split documents while preserving their metadata."""

    all_chunks = []

    for document in documents:

        content = document["content"]

        text_chunks = split_text(content)

        for index, chunk_text in enumerate(text_chunks):

            chunk = {
                "chunk_id": f"{document['doc_id']}_{index}",
                "doc_id": document["doc_id"],
                "title": document["title"],
                "doc_type": document["doc_type"],
                "regions": document["regions"],
                "effective_date": document["effective_date"],
                "access_level": document["access_level"],
                "content": chunk_text,
                "token_count": count_tokens(chunk_text)
            }

            all_chunks.append(chunk)

    return all_chunks
