# AI Engineering Projects

A collection of Python and JavaScript applications exploring how language models use documents, search tools, and APIs to answer questions.

## Projects

| Project | Status | What you can explore |
| --- | --- | --- |
| [Agentic RAG](./agentic-rag/) | MVP complete | A React and FastAPI application that answers questions about LangGraph documentation. |
| [Enterprise IT Support Copilot](./enterprise-it-copilot/) | In development | A modular Python backend with validated settings for an internal IT support assistant. |

## Agentic RAG

How does the application respond when the retrieved documents fall short?

1. LangGraph routes simple conversation directly to the model and sends documentation questions to Pinecone.
2. An LLM checks whether the retrieved passages contain enough information to answer the question.
3. If the passages are insufficient, the workflow searches the web with Tavily and grades the results.
4. If both sources fall short, the workflow rewrites the query once and retries. If evidence is still insufficient, it tells the user.

**Stack** · Python, FastAPI, React, Vite, LangChain, LangGraph, Groq, Hugging Face MiniLM, Pinecone, Tavily

[Run locally](./agentic-rag/README.md#run-locally) · [Architecture](./agentic-rag/README.md#architecture) · [Worked example](./agentic-rag/README.md#worked-example) · [View the interface](./agentic-rag/docs/agentic-rag-desktop.png)

## Enterprise IT Support Copilot

The goal is to help employees find answers in internal IT policies and troubleshooting guides.

**Implemented so far**

- Separate Python packages for API routes, configuration, providers, retrieval workflows, services, and database access.
- [Centralized settings](./enterprise-it-copilot/app/core/config.py) that validate required API keys, mask secrets in normal output, and cache the settings object within each process.
- [Project dependencies](./enterprise-it-copilot/pyproject.toml) managed with uv for Python 3.12 or later.

**Next steps** · Add centralized logging, document uploads, and retrieval from a dedicated IT knowledge base.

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
