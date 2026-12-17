# Agentic RAG · System design

A command-line assistant that answers questions about LangGraph using indexed documentation and can search the web when the documentation falls short.

**The key decision is whether the evidence is sufficient.** A similarity search returns the closest passages it can find. A separate model call checks whether those passages actually answer the user's question. That decision determines whether the graph answers, changes sources, revises the query, or stops.

[Architecture](#architecture) · [Routing rules](#routing-rules) · [Worked example](#worked-example) · [State contract](#state-contract) · [Run locally](#run-locally) · [Verification](#verification)

## Architecture

The project has two entry points. Run [vector_store.py](vector_store.py) to build the knowledge base and [main.py](main.py) to ask one question. Pinecone stores the indexed content between runs. Each question starts with fresh graph state.

### 1. Build the knowledge base

```mermaid
flowchart LR
    A[LangGraph docs] --> B[Extract main text]
    B --> C[Split into chunks]
    C --> D[Embed on CPU]
    D --> E[(Pinecone)]
    C -->|Text and source URL| E
```

| Stage | Implementation | Design detail |
| --- | --- | --- |
| Load | [ingestion.py](ingestion.py) | Fetch the LangGraph overview, Graph API and persistence pages. Extract the HTML `main` element with Beautiful Soup. |
| Split | `RecursiveCharacterTextSplitter` | Target chunks of up to 1,000 characters with 150 characters of overlap to preserve context across boundaries. |
| Embed | [ingestion.py](ingestion.py) and [retrieval.py](retrieval.py) | Both use `sentence-transformers/all-MiniLM-L6-v2` on CPU with normalization enabled. Keep these settings aligned when changing models. |
| Store | [vector_store.py](vector_store.py) | Create `agentic-rag` if missing, using 384 dimensions, cosine similarity and AWS `us-east-1` serverless hosting. Upsert each vector with its text and source URL. |

Each record uses a positional ID such as `chunk_0`. The retriever reads the `text` metadata field as document content. The `source` field travels with the document so the answer generator can associate a passage with its URL.

### 2. Answer a question

[graph.py](graph.py) wires eight nodes together. [nodes.py](nodes.py) implements their behavior. Solid arrows show fixed transitions and dashed arrows show decisions.

![LangGraph workflow showing direct answers, retrieval, grading, web search, query rewriting, answer generation and fallback](workflow.png)

[llm.py](llm.py) configures a single Groq model, `openai/gpt-oss-20b`, with temperature 0, a 30-second timeout and up to two client retries. The router and grader use the Pydantic schemas in [schemas.py](schemas.py) for structured output. Rewriting and answering use text responses.

## Routing rules

The router sends greetings, thanks and simple conversation to `direct_answer`. Factual and technical questions start at `retrieve`, even when the topic falls outside the indexed documentation.

| Current evidence | Grader decision | Next node | Effect |
| --- | --- | --- | --- |
| Either source | Sufficient | `generate` | Answer from the current documents. |
| Pinecone | Insufficient | `web_search` | Search Tavily with the current query. |
| Web, no rewrite yet | Insufficient | `rewrite` | Revise the search query, increment the counter and start again at Pinecone. |
| Web, already rewritten | Insufficient | `fallback` | Return a fixed message explaining that the evidence was insufficient. |

**What gets graded?** [Pinecone retrieval](retrieval.py) requests the four most similar chunks. [Tavily search](web_search.py) requests up to three results at basic search depth. Each retrieval replaces the previous document list. The grader evaluates all passages in the current list together against the original question. An empty list fails immediately without a grading model call.

**What bounds the loop?** Starting at `retry_count = 0`, one question can trigger at most two Pinecone searches, two web searches and one rewrite. The counter tracks query rewrites. Groq's client retries are independent.

## Worked example

Suppose the user asks **“How can I resume a LangGraph thread after a restart?”** The following illustrative run shows why the graph keeps the question and search query separate.

| Step | Node | State change or decision |
| --- | --- | --- |
| 1 | `router` | Selects `knowledge_base`. The original question is also the initial search query. |
| 2 | `retrieve → grade` | The passages explain threads but omit persistence. The grader returns `False`. |
| 3 | `web_search → grade` | Web results replace the passages and still lack enough detail. |
| 4 | `rewrite` | Sets `search_query` to “LangGraph persistent checkpointer resume thread thread_id” and `retry_count` to 1. |
| 5 | `retrieve → grade` | The new passages cover persistence and thread identity. The grader returns `True`. |
| 6 | `generate` | Answers the original question using the second Pinecone result set. The CLI reports `knowledge_base` and retry count 1. |

If step 5 fails, the graph still tries the rewritten query on the web. Only another insufficient web result leads to the fixed fallback.

## State contract

[GraphState](state.py) is a `TypedDict` with `total=False`. Nodes return partial updates. The CLI initializes the first three fields below, and later nodes populate the rest.

| Field | Type | Meaning |
| --- | --- | --- |
| `question` | `str` | Original input used for routing, grading and answering. |
| `search_query` | `str` | Current retrieval text. Only the rewrite node changes it. |
| `retry_count` | `int` | Number of query rewrites, initially 0. |
| `route` | `str` | Initial choice of `direct_answer` or `knowledge_base`. |
| `documents` | `list[Document]` | Latest retrieved passages and metadata. |
| `relevant` | `bool` | Whether the latest batch provides enough evidence. |
| `source` | `str` | Current retrieval source or terminal label, one of `knowledge_base`, `web`, `direct`, `none`. |
| `answer` | `str` | Final generated text, conversational reply or fixed fallback. |

### Reading the output

The CLI prints the answer, source and retry count. A question can start on the `knowledge_base` route and finish with `source = "web"`. The source describes the final outcome, so it cannot tell you every source the graph tried.

For grounded answers, the generator receives numbered passages with source URLs and is prompted to cite them as `[1]`, `[2]` and so on. The numbering starts at 1 within the final batch. The CLI does not print a separate URL list or validate citations. To inspect the mapping in Python after `graph.invoke`, use the returned state.

```python
if result["source"] in {"knowledge_base", "web"}:
    for number, doc in enumerate(result["documents"], start=1):
        print(f"[{number}] {doc.metadata.get('source', 'Unknown')}")
```

## Run locally

Run these commands from the repository root with your virtual environment active.

```bash
cd agentic-rag
uv pip install -r requirements.txt
```

Set the following variables in a local `.env` file or export them in your shell. Keep credentials out of version control.

```dotenv
GROQ_API_KEY=your_groq_key
PINECONE_API_KEY=your_pinecone_key
TAVILY_API_KEY=your_tavily_key
```

```bash
python config.py        # Check that all three variables are present
python vector_store.py  # Build or refresh the index when needed
python main.py          # Ask one question
```

Skip the indexing command if the index is already populated and current. Importing [ingestion.py](ingestion.py) runs loading, splitting and embedding, so the indexing command performs all three steps automatically. Running `python graph.py` regenerates the workflow image.

> **Data flow** — Groq receives the question and, during grading and generation, retrieved text. Pinecone stores text, URLs and vectors and receives query embeddings. Tavily receives the search query when the knowledge base falls short. A rewritten query may still contain details from the original question.

## Verification

Use controlled router and grader outputs to check the graph independently of changing model responses and web results. Each row starts with a fresh state. Grader decisions appear in execution order.

| Test case | Grader decisions | Terminal node | Final source | Rewrites |
| --- | --- | --- | --- | --- |
| Greeting | No grading | `direct_answer` | `direct` | 0 |
| Indexed answer | Pass | `generate` | `knowledge_base` | 0 |
| Web answer | Fail, pass | `generate` | `web` | 0 |
| Rewritten index query succeeds | Fail, fail, pass | `generate` | `knowledge_base` | 1 |
| Rewritten web query succeeds | Fail, fail, fail, pass | `generate` | `web` | 1 |
| Evidence exhausted | Four failures | `fallback` | `none` | 1 |

## Current limitations and next steps

| Current behavior | Suggested improvement |
| --- | --- |
| A provider exception can interrupt the run. The fallback handles insufficient evidence only. | Handle provider errors explicitly and distinguish service failures from missing information. |
| Reindexing overwrites matching positional IDs and can leave stale records if the corpus shrinks. | Track document versions and remove obsolete chunks during refresh. |
| The grader makes one decision for a whole batch. A passing batch may still contain irrelevant passages. | Evaluate passage selection and citation accuracy on a small set of known questions. |
| The graph compiles without a checkpointer and the CLI exits after one answer. | Add thread IDs and persistence if follow-up questions become a requirement. |
