
from app.llm.token_limiter import (
    count_tokens,
    limit_context_chunks,
    count_context_tokens
)


def test_context_does_not_exceed_3000_tokens():
    chunks = [
        {
            "content": "Annual leave policy information. " * 300,
            "metadata": {"title": "Leave Policy"}
        },
        {
            "content": "Employee benefits information. " * 300,
            "metadata": {"title": "Benefits Policy"}
        },
        {
            "content": "Work from home policy information. " * 300,
            "metadata": {"title": "Remote Work Policy"}
        }
    ]

    original_text = "\n".join(
        chunk["content"] for chunk in chunks
    )

    original_tokens = count_tokens(original_text)

    limited_chunks = limit_context_chunks(
        chunks,
        max_tokens=3000
    )

    actual_tokens = count_context_tokens(limited_chunks)

    assert original_tokens > 3000
    assert actual_tokens <= 3000
