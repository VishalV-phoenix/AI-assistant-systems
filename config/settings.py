# ----------------------------
# Memory
# ----------------------------

MEMORY_FILE = "memory/memory.json"


# ----------------------------
# Knowledge Base
# ----------------------------

KNOWLEDGE_FILE = "knowledge/knowledge.json"

KNOWLEDGE_FOLDER = "knowledge/documents"


# ----------------------------
# Retrieval
# ----------------------------

RETRIEVAL_METHOD = "embedding"

# Available methods:
# "chunk"
# "line"
# "embedding" (future)

# ----------------------------
# Line Retrieval
# ----------------------------

LINES_BEFORE = 3
LINES_AFTER = 8

# ----------------------------
# Sliding Window Retrieval
# ----------------------------

WINDOW_SIZE = 10
WINDOW_STEP = 1

# ----------------------------
# Vector Store
# ----------------------------

VECTOR_STORE_FILE = "knowledge/vector_store.json"

# ----------------------------
# Embedding Model
# ----------------------------

EMBEDDING_MODEL = "gemini-embedding-001"

# ----------------------------
# Embedding Retrieval
# ----------------------------

TOP_K = 1

CHUNK_SIZE = 1000