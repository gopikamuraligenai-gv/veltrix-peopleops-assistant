
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.api.dependencies import get_current_employee
from app.api.leave import router as leave_router

from app.ingestion.ingest import ingest_documents
from app.rag.chunking import chunk_documents
from app.rag.vector_store import store_chunks
from app.rag.qa_service import answer_question


# Application readiness status
app_ready = False


# Startup and shutdown lifecycle
@asynccontextmanager
async def lifespan(app: FastAPI):
    global app_ready

    app_ready = False

    try:
        print("Starting document ingestion...")

        # Step 1: Load HR documents
        documents = ingest_documents()

        if not documents:
            raise RuntimeError("No documents were ingested.")

        # Step 2: Split documents into chunks
        chunks = chunk_documents(documents)

        if not chunks:
            raise RuntimeError("No document chunks were created.")

        # Step 3: Store chunks in ChromaDB
        stored_count = store_chunks(chunks)

        if stored_count <= 0:
            raise RuntimeError("No document chunks stored.")

        # Mark application as ready
        app_ready = True

        print(f"Documents loaded: {len(documents)}")
        print(f"Chunks stored: {stored_count}")
        print("Application is ready!")

    except Exception as error:
        app_ready = False
        print(f"Application startup failed: {error}")

    yield

    app_ready = False
    print("Application shutdown complete.")


# Create FastAPI application
app = FastAPI(
    title="Veltrix PeopleOps Assistant",
    description="AI-powered HR assistant",
    version="1.0.0",
    lifespan=lifespan
)


# CORS Configuration
# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Chat request schema
class ChatRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=5000,
        description="Employee's HR question"
    )


# Health check endpoint
@app.get("/health")
def health_check():

    if not app_ready:
        raise HTTPException(
            status_code=503,
            detail="Application is not ready. Document ingestion is incomplete."
        )

    return {
        "status": "ok",
        "service": "Veltrix PeopleOps Assistant",
        "ready": True
    }


# Employee profile endpoint
@app.get("/employee/profile")
def employee_profile(
    employee: dict = Depends(get_current_employee)
):
    return {
        "employee_id": employee["employee_id"],
        "full_name": employee["full_name"],
        "role": employee["role"],
        "region": employee["region"],
        "manager_id": employee["manager_id"]
    }


# Chat endpoint
@app.post("/chat")
def chat(
    request: ChatRequest,
    employee: dict = Depends(get_current_employee)
):
    if not app_ready:
        raise HTTPException(
            status_code=503,
            detail="Application is not ready."
        )

    try:
        result = answer_question(
            query=request.question,
            employee=employee
        )

        return {
            "employee_id": employee["employee_id"],
            "question": request.question,
            "answer": result["answer"],
            "citations": result["citations"]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# Register leave management APIs
app.include_router(leave_router)
