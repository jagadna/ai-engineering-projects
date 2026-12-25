# AI Engineering Projects

Two applications built with React, FastAPI and LangGraph explore how retrieval-augmented generation (RAG) can answer questions about technical documentation and internal IT policies.

## Projects

| Project | Status | What you can explore |
| --- | --- | --- |
| [Agentic RAG](./agentic-rag/README.md) | MVP complete | Ask about LangGraph documentation and follow how the workflow handles missing evidence. |
| [Enterprise IT Support Copilot](./enterprise-it-copilot/README.md) | MVP complete | Manage an IT knowledge base, ask policy questions and inspect the sources behind each answer. |

## Agentic RAG

How does the application respond when the retrieved documents fall short?

1. LangGraph routes simple conversation directly to the model and sends documentation questions to Pinecone.
2. An LLM checks whether the retrieved passages contain enough information to answer the question.
3. If the passages are insufficient, the workflow searches the web with Tavily and grades the results.
4. If both sources fall short, the workflow rewrites the query once and retries. If evidence is still insufficient, it tells the user.

**Stack** · Python, FastAPI, React, Vite, LangChain, LangGraph, Groq, Hugging Face MiniLM, Pinecone, Tavily

[Run locally](./agentic-rag/README.md#run-locally) · [Architecture](./agentic-rag/README.md#architecture) · [Worked example](./agentic-rag/README.md#worked-example) · [View the interface](./agentic-rag/docs/agentic-rag-desktop.png)

## Enterprise IT Support Copilot

How does the copilot find a password policy when an employee asks about *changing* a password and the policy calls it a *reset*?

1. Support teams upload PDF, DOCX, TXT or Markdown files through the desktop interface. The ingestion service checks for duplicates within each department and indexes the text in Pinecone and SQLite.
2. Semantic search finds related wording, while BM25 keyword search helps locate exact terms such as VPN error codes. Reciprocal Rank Fusion combines the rankings, then a cross-encoder reranks the passages.
3. LangGraph checks whether the passages answer the question. If evidence is insufficient, it rewrites the query and retries once by default.
4. The chat interface links numbered citations to filenames and page numbers when available. Eligible public questions can use Tavily when the user enables web search.

**Stack** · Python, FastAPI, React, Vite, LangGraph, Groq, Sentence Transformers, Pinecone, SQLite FTS5, Tavily

[Run locally](./enterprise-it-copilot/README.md#quick-start) · [Architecture](./enterprise-it-copilot/README.md#architecture) · [Try a policy question](./enterprise-it-copilot/README.md#try-a-policy-question) · [View all four screenshots](./enterprise-it-copilot/README.md#interface)

## Roadmap

- Evaluate retrieval quality, answer grounding, and citation accuracy.
- Trace workflow decisions and monitor latency.
- Explore multi-agent workflows and Model Context Protocol (MCP) integrations.
- Package applications with Docker and deploy them to the cloud.

## Configuration

Each project has its own setup. Keep API keys in environment variables or a local `.env` file in the relevant project directory. Exclude secrets from Git and keep provider credentials on the backend.

## Author

Nallakantham Jagadeesh  
Software Developer | AI Engineering
