# Veltrix PeopleOps Assistant

An AI-powered HR PeopleOps Assistant built using **Python, FastAPI, Retrieval-Augmented Generation (RAG), OpenAI, ChromaDB, SQLite, and React**.

The application helps employees interact with HR policies, retrieve leave information, and perform leave-related operations through an AI assistant with role-based access control and employee confirmation.

## Application Screenshots

### AI PeopleOps Assistant
![AI Assistant](screenshots/ai-assistant.webp)

### Leave Dashboard
![Leave Dashboard](screenshots/leave-dashboard.webp)

### Leave Requests
![Leave Requests](screenshots/leave-requests.webp)

### HR Policies
![HR Policies](screenshots/hr-policies.webp)

## Key Features

- **AI-powered HR assistant:** Answers employee questions using company HR documents.
- **Retrieval-Augmented Generation (RAG):** Retrieves relevant document chunks and generates context-aware responses.
- **Document ingestion:** Supports PDF, DOCX, HTML, and Markdown documents, including OCR for scanned PDFs.
- **Source citations:** Provides document references to support generated answers.
- **Leave management:** Retrieves leave balances, lists leave requests, and prepares leave applications and cancellations.
- **Employee confirmation:** Requires explicit employee confirmation before applying or cancelling leave.
- **Role-based access control:** Supports employee, manager, and HR access restrictions.
- **Region-based filtering:** Restricts access to documents and employee information according to region.
- **Token control:** Limits the retrieved context for each LLM call to a maximum of 3,000 tokens.
- **Docker deployment:** Runs the backend through Docker Compose.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| LLM | OpenAI |
| RAG | Retrieval-Augmented Generation |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Database | SQLite |
| Document Processing | PyMuPDF, python-docx, BeautifulSoup |
| OCR | Tesseract |
| Tokenization | tiktoken |
| Containerization | Docker, Docker Compose |
| Testing | pytest |

## Project Structure

```text
veltrix-peopleops/
│
├── app/
│   ├── api/
│   │   ├── dependencies.py
│   │   └── leave.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   ├── db/
│   │   └── database.py
│   │
│   ├── ingestion/
│   │   ├── document_loader.py
│   │   └── ingest.py
│   │
│   ├── llm/
│   │   ├── provider.py
│   │   └── token_limiter.py
│   │
│   ├── rag/
│   │   ├── chunking.py
│   │   ├── qa_service.py
│   │   ├── retriever.py
│   │   └── vector_store.py
│   │
│   ├── tools/
│   │   ├── leave_tools.py
│   │   └── tool_registry.py
│   │
│   └── main.py
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── screenshots/
│   ├── ai-assistant.webp
│   ├── hr-policies.webp
│   ├── leave-dashboard.webp
│   └── leave-requests.webp
│
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── DESIGN.md
└── README.md
```

## Prerequisites

- Python 3.11 or later
- Node.js and npm
- Docker Desktop
- OpenAI API key
- Tesseract OCR (for local execution)

## Configuration

Create your environment file from the example:

```powershell
Copy-Item .env.example .env
```

Configure the following values in `.env`:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4.1-mini
MAX_LLM_CONTEXT_TOKENS=3000
```

**Important:** Never commit `.env` or real API keys to GitHub.

## Running with Docker

Make sure the assessment-provided `data/` directory is available in the project root. It contains the documents and SQLite database required by the application.

Start the application:

```bash
docker compose up --build
```

Check application health:

```text
http://localhost:8000/health
```

Open the API documentation:

```text
http://localhost:8000/docs
```

## Running the Backend Locally

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
python -m uvicorn app.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

## Running the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the frontend URL displayed by Vite in the terminal.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health status |
| POST | `/chat` | Ask HR-related questions |
| GET | `/employee/profile` | Retrieve employee profile |
| GET | `/leave/balance` | Retrieve leave balance |
| GET | `/leave/requests` | List employee leave requests |
| GET | `/leave/team` | Retrieve authorized team leave information |
| POST | `/leave/confirm-application` | Confirm a pending leave application |
| POST | `/leave/confirm-cancellation` | Confirm a pending leave cancellation |

Employee identity is resolved through the `X-Employee-Id` request header in this assessment implementation.

## AI Tools

The assistant exposes the following tools:

1. `get_leave_balance` – Retrieves the employee's leave balance.
2. `list_leave_requests` – Lists the employee's leave requests.
3. `get_team_leave` – Retrieves authorized team leave information.
4. `apply_leave` – Prepares a leave application that requires employee confirmation.
5. `cancel_leave` – Prepares a leave cancellation that requires employee confirmation.

Leave operations are not executed until the employee explicitly confirms the pending action.

## Security and Access Control

- Employee, manager, and HR roles have different access permissions.
- Region-based document filtering is applied during retrieval.
- Unauthorized documents are filtered before sending context to the LLM.
- Employee leave information is restricted according to access permissions.
- Leave application and cancellation require explicit confirmation.
- LLM context is limited to 3,000 tokens per call.

## Testing

Run the automated test suite:

```bash
pytest -v
```

The tests cover:

- Leave application and cancellation confirmation.
- RAG retrieval and citations.
- Role-based document access.
- Token limits.
- LLM tool-calling flow.
- Vector-store functionality.

## Design Documentation

Refer to [DESIGN.md](DESIGN.md) for the architecture, technical decisions, security considerations, and implementation details.

## Author

**Gopika Murali**

Generative AI & Agentic AI Engineer

GitHub: [gopikamuraligenai-gv](https://github.com/gopikamuraligenai-gv)

---

*Built as part of the Veltrix PeopleOps Assistant technical assessment.*