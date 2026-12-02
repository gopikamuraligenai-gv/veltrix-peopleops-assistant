
import os
import tiktoken


ENCODING = tiktoken.get_encoding("cl100k_base")

MAX_CONTEXT_TOKENS = int(
    os.getenv("MAX_LLM_CONTEXT_TOKENS", "3000")
)


def count_tokens(text: str) -> int:
    """Count tokens using cl100k_base."""
    return len(ENCODING.encode(text))


def limit_context_chunks(
    chunks: list,
    max_tokens: int = MAX_CONTEXT_TOKENS
) -> list:
    """
    Select and trim retrieved document chunks so that
    combined corpus content does not exceed max_tokens.
    """

    if max_tokens <= 0:
        raise ValueError("max_tokens must be greater than zero")

    limited_chunks = []
    remaining_tokens = max_tokens

    for chunk in chunks:

        if remaining_tokens <= 0:
            break

        content = chunk["content"]
        tokens = ENCODING.encode(content)

        if len(tokens) <= remaining_tokens:
            selected_tokens = tokens
        else:
            selected_tokens = tokens[:remaining_tokens]

        selected_content = ENCODING.decode(selected_tokens)

        if selected_content.strip():
            limited_chunk = chunk.copy()
            limited_chunk["content"] = selected_content
            limited_chunk["token_count"] = len(selected_tokens)

            limited_chunks.append(limited_chunk)

            remaining_tokens -= len(selected_tokens)

    return limited_chunks


def count_context_tokens(chunks: list) -> int:
    """Count the combined tokens in selected corpus chunks."""

    combined_context = "\n".join(
        chunk["content"] for chunk in chunks
    )

    return count_tokens(combined_context)
