# Full-Stack AI Chat API

A learning project that combines **FastAPI, Streamlit, Groq, WebSockets, and sentence embeddings** to demonstrate an AI chat workflow with streamed responses and asynchronous document embedding generation.

> **Project status:** This repository demonstrates chat and embedding generation. It does **not** currently implement retrieval-augmented generation (RAG), persistent user accounts, or authentication.

## Features

- FastAPI backend with a REST chat endpoint.
- WebSocket endpoint for token-by-token response streaming.
- Groq-hosted LLM inference.
- Recent conversation context held in application memory.
- Document upload and background embedding generation with Sentence Transformers.
- Local JSON storage for generated text chunks and vectors.
- Streamlit frontend.

## Architecture

```text
Streamlit UI
   | REST / WebSocket
   v
FastAPI
   |----------------------> Groq chat completion API
   |
   +--> Upload endpoint
          |
          v
       Background task
          |
          v
     Read and chunk text
          |
          v
 SentenceTransformer embeddings
          |
          v
 document_embeddings.json
```

## Request flow

### Chat over HTTP

1. The client sends a question to `POST /chat`.
2. FastAPI validates the JSON body with the `Question` Pydantic model.
3. The question is appended to the process-wide `conversation_history` list.
4. The latest messages and system prompt are sent to Groq.
5. The assistant response is appended to memory and returned as JSON.

### Streaming chat

The `/ws` WebSocket accepts a connection, receives text messages, sends the recent conversation to Groq with streaming enabled, and forwards generated text chunks to the connected client.

### Document processing

1. The client sends a file to `POST /upload`.
2. FastAPI writes the uploaded file under `uploads/`.
3. A `BackgroundTasks` job reads the file and splits its text into fixed-size character chunks.
4. Each chunk is encoded with `all-MiniLM-L6-v2`.
5. Text, embedding vectors, and source filenames are appended to `document_embeddings.json`.

**Important:** The current code generates and stores embeddings, but does not search them or use retrieved chunks to answer questions. That retrieval step is required before this can be described as RAG.

## Technology

| Component | Technology |
|---|---|
| API | FastAPI |
| ASGI server | Uvicorn |
| UI | Streamlit |
| LLM inference | Groq |
| Streaming | WebSockets |
| Embeddings | Sentence Transformers, `all-MiniLM-L6-v2` |
| Validation | Pydantic |
| Background work | FastAPI BackgroundTasks |
| Local storage | JSON files |

## Run locally

Create and activate a virtual environment, then install the dependencies used by the project:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install fastapi uvicorn streamlit groq python-dotenv sentence-transformers python-multipart numpy
```

Create a local `.env` file:

```env
GROQ_API_KEY=replace_with_your_key
```

Never commit real API keys. Start the backend and frontend in separate terminals:

```bash
uvicorn main:app --reload
```

```bash
streamlit run app.py
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- Streamlit: http://localhost:8501

## API surface

| Interface | Purpose |
|---|---|
| `GET /` | Health-style welcome response |
| `POST /chat` | Non-streaming chat completion |
| `POST /upload` | Save a file and enqueue embedding generation |
| `WS /ws` | Stream chat completion tokens |

Example `POST /chat` body:

```json
{
  "question": "Explain vector embeddings in simple terms."
}
```

## Security and engineering limitations

The current implementation is for local learning and should not be exposed as a public production service yet.

- **No authentication or authorization:** chat, upload, and WebSocket interfaces are not protected by user identity or access tokens.
- **Shared conversation state:** `conversation_history` is a module-level list, so different clients share one history. It is not per-user or per-session memory.
- **Upload hardening needed:** validate file type and size, generate server-side filenames, prevent path traversal, and store uploads outside a public/static directory.
- **No retrieval pipeline:** stored embeddings are not queried; add similarity search and context assembly before claiming RAG.
- **Local file persistence:** JSON storage is not designed for concurrent writes or multi-worker deployment.
- **CORS:** the current allowlist is limited to local Streamlit origins; update it deliberately for a deployed frontend.
- **Secrets:** keep `GROQ_API_KEY` in environment configuration and rotate it immediately if it has ever been committed.

## Next engineering milestones

1. Add per-user conversation/session isolation.
2. Add authentication and authorization if the app becomes multi-user.
3. Harden upload validation and storage.
4. Add vector similarity retrieval and source-grounded answer generation (RAG).
5. Add tests for chat, WebSocket, upload validation, and embedding persistence.
6. Replace shared JSON state with a database/vector store for concurrent use.

## Author

Vishalakshi Amale
