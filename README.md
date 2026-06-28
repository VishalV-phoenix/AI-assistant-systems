# LLM System Design

A modular command-line AI assistant built to explore the core building blocks of modern LLM applications.

This project was created as a hands-on learning exercise to understand how production LLM systems are structured beyond a simple chatbot. It combines conversation memory, Retrieval-Augmented Generation (RAG), vector embeddings, multiple retrieval strategies, and Model Context Protocol (MCP) integration into a modular architecture.

---

## Features

- Conversation memory
- PDF document ingestion
- Automatic document summarization
- Embedding generation and vector storage
- Retrieval-Augmented Generation (RAG)
- Multiple retrieval strategies
  - Chunk Retrieval
  - Line Retrieval
  - Sliding Window Retrieval
  - Embedding Similarity Retrieval
- MCP (Model Context Protocol) integration
- Developer diagnostics mode
- Modular project structure

---

## Screenshots

### System Startup

![Startup](screenshots/startup.png)

---

### Available Commands

![Commands](screenshots/help.png)

---

### Developer Diagnostics

![Developer Mode](screenshots/developer_mode.png)

---

## Project Structure

```
.
├── config/
│   └── settings.py
│
├── knowledge/
│   ├── ingestion.py
│   ├── retrieval.py
│   ├── knowledge_manager.py
│   └── documents/
│
├── llm/
│   ├── chat.py
│   ├── client.py
│   ├── embedding_client.py
│   └── prompts.py
│
├── memory/
│   ├── memory_manager.py
│   └── memory.json
│
├── mcp_client/
├── mcp_servers/
│
├── utils/
│
└── main.py
```

---

## How It Works

1. A PDF is ingested into the knowledge base.
2. Text is extracted and summarized.
3. The document is split into chunks.
4. Embeddings are generated for each chunk and stored locally.
5. User queries are checked to determine whether retrieval is required.
6. The selected retrieval strategy finds the most relevant context.
7. Conversation memory and retrieved context are combined into the final prompt.
8. The LLM generates a response.
9. Developer Mode displays retrieval diagnostics and prompt statistics.

---

## Retrieval Methods

The retrieval strategy can be configured in `config/settings.py`.

| Method | Description |
|---------|-------------|
| Chunk | Character-based chunk retrieval |
| Line | Retrieves matching lines with surrounding context |
| Window | Sliding window retrieval |
| Embedding | Vector similarity search using embeddings |

---

## Developer Mode

Developer Mode provides additional information for debugging and understanding the retrieval pipeline.

It displays:

- Retrieval status
- Retrieval method
- Retrieved document
- Retrieved chunks
- Similarity scores
- Prompt statistics
- Conversation memory usage

---

## Technologies Used

- Python
- OpenAI-compatible API
- Google Gemini Embeddings
- MCP (Model Context Protocol)
- PyPDF
- Cosine Similarity Search

---

## Future Improvements

- Streamlit web interface
- Hybrid keyword + vector retrieval
- Better retrieval evaluation
- Multiple document querying
- Persistent vector database (FAISS / ChromaDB)

---

## Purpose

This project was built to learn the internal architecture of LLM-powered systems, including:

- Prompt engineering
- Memory management
- Retrieval-Augmented Generation (RAG)
- Embeddings
- Semantic search
- Modular system design
- MCP tool integration