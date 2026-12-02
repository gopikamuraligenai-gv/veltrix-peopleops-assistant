
from datetime import date

from app.rag.vector_store import collection


ROLE_ACCESS = {
    "employee": ["all"],
    "manager": ["all", "managers"],
    "hr": ["all", "hr"]
}


REGION_FIELDS = {
    "IN": "region_IN",
    "US": "region_US",
    "DE": "region_DE"
}


def build_security_filter(employee: dict) -> dict:
    """
    Build region and role-based ChromaDB security filters.
    """

    role = employee["role"].lower()
    region = employee["region"].upper()

    # Validate employee role
    if role not in ROLE_ACCESS:
        raise PermissionError("Unknown employee role")

    # Validate employee region
    if region not in REGION_FIELDS:
        raise PermissionError("Unsupported employee region")

    allowed_access = ROLE_ACCESS[role]

    # Region filter: GLOBAL OR employee's region
    region_filter = {
        "$or": [
            {"region_GLOBAL": True},
            {REGION_FIELDS[region]: True}
        ]
    }

    # Access-level filter
    if len(allowed_access) == 1:
        access_filter = {
            "access_level": allowed_access[0]
        }
    else:
        access_filter = {
            "$or": [
                {"access_level": access}
                for access in allowed_access
            ]
        }

    # Combine region and access filters
    return {
        "$and": [
            region_filter,
            access_filter
        ]
    }


def retrieve_documents(
    query: str,
    employee: dict,
    n_results: int = 5
) -> list:
    """
    Retrieve documents based on semantic similarity,
    employee region, role, and effective date.
    """

    if not query or not query.strip():
        return []

    if collection.count() == 0:
        return []

    if n_results <= 0:
        return []

    # Build employee-specific security filter
    security_filter = build_security_filter(employee)

    # Retrieve only authorized document chunks
    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count()),
        where=security_filter
    )

    retrieved_chunks = []

    if not results["documents"] or not results["documents"][0]:
        return retrieved_chunks

    today = date.today().isoformat()

    for index, content in enumerate(results["documents"][0]):

        metadata = results["metadatas"][0][index]

        # Exclude future-effective documents
        if metadata["effective_date"] > today:
            continue

        retrieved_chunks.append({
            "content": content,
            "metadata": metadata,
            "distance": results["distances"][0][index]
        })

    return retrieved_chunks
