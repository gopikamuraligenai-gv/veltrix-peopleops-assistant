
import tiktoken

from app.db.database import get_employee_by_id
from app.rag.retriever import retrieve_documents
from app.rag.qa_service import build_context


encoding = tiktoken.get_encoding("cl100k_base")


def test_qa_context_token_limit_citations_and_security():

    employee = get_employee_by_id("E2004")

    assert employee is not None

    chunks = retrieve_documents(
        query="What are the annual leave and employee benefits policies?",
        employee=employee,
        n_results=10
    )

    context, citations = build_context(chunks)

    token_count = len(encoding.encode(context))

    # Verify 3000-token limit
    assert token_count <= 3000

    # Verify citations
    assert len(citations) > 0

    # Verify unauthorized HR documents are excluded
    citation_titles = [
        citation["title"] for citation in citations
    ]

    assert "Compensation Bands 2026" not in citation_titles
    assert "Performance Improvement Plan Guidelines" not in citation_titles
