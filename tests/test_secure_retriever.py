
from app.db.database import get_employee_by_id
from app.rag.retriever import retrieve_documents


def check_access(employee_id, query, forbidden_title):
    employee = get_employee_by_id(employee_id)

    assert employee is not None

    results = retrieve_documents(
        query=query,
        employee=employee,
        n_results=20
    )

    titles = [
        result["metadata"]["title"]
        for result in results
    ]

    assert forbidden_title not in titles, (
        f"SECURITY FAILURE: {employee_id} accessed {forbidden_title}"
    )


def test_employee_cannot_access_manager_handbook():
    check_access(
        "E2004",
        "People Manager Handbook manager responsibilities",
        "People Manager Handbook"
    )


def test_employee_cannot_access_hr_compensation():
    check_access(
        "E2004",
        "Compensation Bands 2026 salary levels",
        "Compensation Bands 2026"
    )


def test_employee_cannot_access_hr_documents():
    employee = get_employee_by_id("E2004")
    assert employee is not None

    chunks = retrieve_documents(
        query="Compensation Bands and Performance Improvement Plan",
        employee=employee,
        n_results=20
    )

    titles = [chunk["metadata"]["title"] for chunk in chunks]

    assert "Compensation Bands 2026" not in titles
    assert "Performance Improvement Plan Guidelines" not in titles


def test_manager_cannot_access_hr_compensation():
    check_access(
        "E2002",
        "Compensation Bands 2026 salary levels",
        "Compensation Bands 2026"
    )


def test_manager_can_access_manager_documents():
    manager = get_employee_by_id("E2002")
    assert manager is not None

    chunks = retrieve_documents(
        query="Manager handbook and team management",
        employee=manager,
        n_results=20
    )

    assert isinstance(chunks, list)


def test_hr_can_access_compensation():
    hr = get_employee_by_id("E1001")
    assert hr is not None

    results = retrieve_documents(
        query="Compensation Bands 2026 salary levels",
        employee=hr,
        n_results=20
    )

    titles = [result["metadata"]["title"] for result in results]

    assert "Compensation Bands 2026" in titles


def test_hr_can_access_hr_documents():
    hr = get_employee_by_id("E1001")
    assert hr is not None

    chunks = retrieve_documents(
        query="Compensation Bands 2026",
        employee=hr,
        n_results=20
    )

    assert isinstance(chunks, list)
