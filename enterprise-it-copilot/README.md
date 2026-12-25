# Enterprise IT Support Copilot

![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB) ![FastAPI](https://img.shields.io/badge/API-FastAPI-087F73) ![LangGraph](https://img.shields.io/badge/Workflow-LangGraph-245345) ![React 19](https://img.shields.io/badge/React-19-126B88)

A desktop web app for answering IT support questions from company policies and troubleshooting guides. Employees can check which file and page an answer cites. Support teams can upload documents, monitor indexing and remove outdated material.

[Interface](#interface) · [Quick start](#quick-start) · [Try a policy question](#try-a-policy-question) · [Architecture](#architecture) · [API](#api) · [Limitations](#limitations)

## Interface

| Chat in light mode | Chat in dark mode |
| --- | --- |
| [![Light theme with suggested IT questions and the web search toggle](frontend/screenshots/desktop.png)](frontend/screenshots/desktop.png) | [![Dark theme with the multiline composer and chat sidebar](frontend/screenshots/dark.png)](frontend/screenshots/dark.png) |
| **Answer with a web citation** | **Knowledge Base** |
| [![A web answer with an inline reference and expanded source link](frontend/screenshots/web.png)](frontend/screenshots/web.png) | [![Document list with indexing status, chunk counts and upload controls](frontend/screenshots/documents.png)](frontend/screenshots/documents.png) |

Select a screenshot to view it at full size.

- **Chat** supports Markdown, highlighted code blocks, copying, retrying and regenerating answers. Select a numbered reference to jump to its source. Internal citations show the filename and page when available. Web citations link to the public page.
- **Conversations** stay available while you switch between Chat and Knowledge Base. Rename or delete them from the sidebar. Reloading the browser clears the conversation history.
- **Knowledge Base** supports drag-and-drop uploads, duplicate detection, department filtering and confirmed deletion. Search filters filenames on the current page.
- **Web search** starts off. Enabling it allows the router to consider public sources for eligible questions.

## Technology stack

| Layer | Technology | Role |
| --- | --- | --- |
| Desktop interface | React 19, Vite, Lucide, React Markdown | Chat, citations and document management |
| API | FastAPI, Pydantic, Uvicorn | Request validation, file uploads and JSON responses |
| Workflow | LangGraph, LangChain, Groq | Route questions, grade evidence, rewrite queries and generate answers |
| Retrieval | Pinecone, SQLite FTS5 | Semantic similarity and keyword search with BM25 |
| Local models | Sentence Transformers, Hugging Face | Embed text with MiniLM and rerank passages with a cross-encoder |
| Public search | Tavily | Retrieve web results for permitted queries |

## Quick start

Use Python 3.12 or later, uv, Node.js 20.19+ on the 20.x line or 22.12+, npm and SQLite with FTS5. The backend requires Groq, Pinecone and Tavily credentials at startup, even when web search is disabled. The first retrieval or upload may download model weights.

### 1. Start FastAPI

```bash
git clone https://github.com/jagadna/ai-engineering-projects.git
cd ai-engineering-projects/enterprise-it-copilot
uv sync --locked
```

Create a local `.env` in `enterprise-it-copilot/`. Replace the placeholders and keep the file out of Git.

```dotenv
GROQ_API_KEY=replace_me
PINECONE_API_KEY=replace_me
TAVILY_API_KEY=replace_me
PINECONE_INDEX_NAME=enterprise-it-copilot
```

Use a dedicated Pinecone index. The provider can create the index if the account has permission. The default embedding model produces 384-dimensional vectors.

```bash
uv run uvicorn app.main:app --reload
```

Open [API docs](http://127.0.0.1:8000/docs) or [health](http://127.0.0.1:8000/health). The health endpoint confirms that FastAPI is running. It does not test external providers.

### 2. Start React

In a second terminal, from `enterprise-it-copilot/`, run

```bash
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

Open [IT Copilot](http://localhost:5173). The frontend defaults to `http://127.0.0.1:8000`. To change it, set `VITE_API_BASE_URL` in `frontend/.env.local`. Keep provider keys on the backend.

## Try a policy question

Use synthetic documents for this demo. In **Knowledge Base**, select the IT department and upload a file named `password_policy.txt` containing the following text.

> Employees must reset their passwords every 90 days. Passwords must contain at least 12 characters.

After indexing, open **Chat**, leave web search off and ask “How often do employees reset their passwords?” Check that the answer says **90 days** and cites the uploaded file. To test the same path without the UI, run

```bash
curl -sS http://127.0.0.1:8000/chat \
  -H 'Content-Type: application/json' \
  -d '{"question":"How often do employees reset their passwords?","department":"IT","web_search_allowed":false}'
```

On a fresh index, ask “How many paid vacation days do I get?” The sample policy provides no evidence for that question. Expect a fallback after the retry budget is exhausted. Uploading the same file again in IT should return `duplicate`.

## Architecture

### Design decisions

- **Combine semantic and keyword search.** An employee might ask how to *change* a password when the policy uses *reset*. Embeddings help match those phrases. BM25 helps locate exact terms such as VPN error codes. Reciprocal Rank Fusion combines the two lists using position, so their scores can use different scales.
- **Rerank a small candidate set.** The cross-encoder reads each question and passage together. Running it on the top ten fused candidates limits the work per question.
- **Bound the retry loop.** When evidence is insufficient, LangGraph can rewrite the search query once by default. The grader still evaluates the passages against the original question. If evidence remains insufficient, the workflow returns a fallback.

### Document ingestion

```mermaid
flowchart TD
    A[React Knowledge Base] --> B[FastAPI upload]
    B --> C[Validate file and compute SHA-256]
    C --> D{Department and hash}
    D -->|Already indexed| E[Return duplicate]
    D -->|In progress| F[Return processing]
    D -->|New or retryable| G[Register and load text]
    G --> H[Clean, split and attach chunk IDs]
    H --> I[Embed and index in Pinecone]
    I --> J[Write text to SQLite FTS5]
    J --> K[Compare indexed counts]
    K -->|Match| L[Mark indexed]
    K -->|Mismatch| M[Mark failed]
```

The upload endpoint accepts PDF, DOCX, TXT and Markdown files up to 10 MiB. It uses a temporary directory and removes the original file after processing. The document registry and full-text index live in `data/copilot.db`. Each chunk has the same ID in Pinecone and SQLite, so retrieval can merge the two rankings.

### Question answering

```mermaid
flowchart TD
    A[React chat] --> B[FastAPI chat service]
    B --> C{LangGraph router}
    C -->|Greeting| D[Direct reply]
    C -->|Internal or web disabled| E[Hybrid retrieval]
    E --> F[Rank fusion and cross-encoder]
    F --> G{Enough internal evidence?}
    G -->|Yes| H[Generate answer with citations]
    G -->|Retry available| I[Rewrite query]
    I --> E
    G -->|Retries exhausted| J[Fallback]
    C -->|Public and web enabled| K{Web query checks pass?}
    K -->|Yes| L[Tavily search]
    K -->|No| J
    L --> M{Enough web evidence?}
    M -->|Yes| H
    M -->|No| J
```

This diagram shows the effective behavior. After an internal miss, the grading edge can select the web node, but the node requires the original route to be `web_search`. An internal query therefore falls back without calling Tavily. The web toggle permits eligible searches and does not force them.

### How passages are selected

| Stage | Default behavior |
|---|---|
| Split | Use the embedding tokenizer with a 200-token chunk target and 30-token overlap. |
| Retrieve | Request up to 10 dense matches from Pinecone and 10 lexical matches from SQLite FTS5 using BM25. |
| Fuse | Reciprocal Rank Fusion combines ranks by chunk ID. Each list contributes `1 / (60 + rank)`, starting at rank 1. Keep up to 10 candidates. |
| Rerank | Score each query and passage together with `cross-encoder/ms-marco-MiniLM-L6-v2`. Discard scores below 0 and keep up to 4 passages. |
| Grade | Check whether the context supports the original question. Empty context fails immediately. Allow one internal query rewrite by default. |
| Answer | Groq serves `openai/gpt-oss-20b`. The backend maps numbered references in the answer to source metadata. |

See [retrieval service](app/services/retrieval_service.py), [graph nodes](app/graph/nodes.py), [conditional edges](app/graph/edges.py) and [settings](app/core/config.py).

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Check application status |
| POST | `/chat` | Submit a question and receive an answer, route, citations and retry count |
| POST | `/documents/upload` | Supply multipart fields `file` and `department` |
| GET | `/documents?department=IT&limit=20&offset=0` | List documents by department, newest first |
| DELETE | `/documents/{document_id}?department=IT` | Remove indexed vectors, text chunks and the document record |

Deletion is blocked during processing. The service requests Pinecone deletion first, then deletes the document row and its SQLite FTS5 entries in one local transaction. Failures across the two stores may require reconciliation.

### Example chat response

An illustrative response to the [sample policy question](#try-a-policy-question) is shown below. The exact wording and chunk ID vary.

```json
{
  "question": "How often do employees reset their passwords?",
  "answer": "Employees must reset their passwords every 90 days. [1]",
  "route": "knowledge_base",
  "citations": [
    {
      "reference": 1,
      "source_type": "knowledge_base",
      "file_name": "password_policy.txt",
      "title": null,
      "url": null,
      "page": null,
      "chunk_id": "c0be27f9-fce9-43f5-984d-e3acedba30c7_chunk_0"
    }
  ],
  "retry_count": 0
}
```

The `route` field records the router’s decision. To see which sources the answer cites, match each inline number to `citations[].reference`. The `retry_count` field counts internal query rewrites.

## Project structure

```text
enterprise-it-copilot/
├── app/
│   ├── main.py           FastAPI startup, CORS and routes
│   ├── api/              Endpoints and Pydantic schemas
│   ├── core/             Settings, logging and exception handling
│   ├── db/               SQLite schema and document registry
│   ├── graph/            LangGraph state, nodes and routing rules
│   ├── providers/        Model, vector store and search clients
│   ├── rag/              Document processing, retrieval and ranking
│   └── services/         Chat, ingestion, retrieval and deletion
├── frontend/
│   ├── src/              React pages, components and API clients
│   └── screenshots/      Desktop interface previews
├── tests/                Python unit tests
├── pyproject.toml        Python dependencies and project metadata
└── uv.lock               Locked Python dependencies
```

## Development checks

From the project directory, run

```bash
uv run python -m pytest -q
npm --prefix frontend run lint
npm --prefix frontend run build
```

## Limitations

- **Access control.** This is a local demonstration. The client supplies the department and web preference. Authentication and server-side authorization are still needed before shared deployment.
- **Data handling.** Pinecone stores vectors and chunk text. Groq receives prompts and selected context. Disabling Tavily does not make the app offline. Use non-sensitive demo material.
- **Conversation history.** Each chat request sends one question. Include the relevant details again when asking a follow-up.
- **Evidence quality.** Citations identify the sources referenced by the model. They do not independently verify each claim or the freshness of a web page.

## Roadmap

- Trace graph decisions and measure latency and token usage with LangSmith.
- Evaluate retrieval recall, answer correctness, citation support and fallback behavior on a labeled question set.
- Add authentication, document permissions and recovery for interrupted indexing or deletion.
- Package the application with Docker and document deployment.
