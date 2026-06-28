
from config.settings import RETRIEVAL_METHOD
from config.settings import (
    LINES_BEFORE,
    LINES_AFTER
)

from config.settings import (
    WINDOW_SIZE,
    WINDOW_STEP
)

from llm.embedding_client import generate_embedding
from knowledge.knowledge_manager import load_vector_store
from utils.similarity import cosine_similarity
from config.settings import TOP_K
from config.settings import DOCUMENT_THRESHOLD
from config.settings import CHUNK_THRESHOLD

# ----------------------------
# Find Relevant Document
# ----------------------------

def find_relevant_document(question, knowledge):

    question_embedding = generate_embedding(
        question
    )

    best_doc = None
    best_score = -1

    for doc in knowledge["documents"]:

        score = cosine_similarity(
            question_embedding,
            doc["summary_embedding"]
        )

        if score > best_score:

            best_score = score
            best_doc = doc

    if best_score < DOCUMENT_THRESHOLD:
        return None

    return best_doc


# ----------------------------
# Retrieve Passage
# ----------------------------

def retrieve_passage_chunk(doc, question):

    with open(
        doc["text_file"],
        "r",
        encoding="utf-8"
    ) as file:

        text = file.read()

    chunk_size = 1000

    chunks = []

    for i in range(
        0,
        len(text),
        chunk_size
    ):

        chunks.append(
            text[i:i + chunk_size]
        )

    question_words = question.lower().split()

    best_chunk = ""
    best_score = 0

    for chunk in chunks:

        score = 0

        lower_chunk = chunk.lower()

        for word in question_words:

            if word in lower_chunk:

                score += 1

        if score > best_score:

            best_score = score
            best_chunk = chunk

    return {
        "passage": best_chunk,
        "debug": {
            "method": "chunk",
            "score": best_score,
        }
    }


# ----------------------------
# Retrieve Context
# ----------------------------

def retrieve_context(question, knowledge):

    doc = find_relevant_document(
        question,
        knowledge
    )

    if not doc:

        return None

    result = retrieve_passage(
        doc,
        question
    )

    if result["passage"] == "":
        return None

    return {
        "filename": doc["filename"],
        "passage": result["passage"],
        "debug": result["debug"]
    }

def build_document_context(retrieved):

    if not retrieved:
        return ""

    return f"""
Retrieved Context:
Source: {retrieved['filename']}

{retrieved['passage']}
"""

def retrieve_passage_line(doc, question):

    with open(
        doc["text_file"],
        "r",
        encoding="utf-8"
    ) as file:

        lines = file.readlines()

    question_words = question.lower().split()

    best_index = 0
    best_score = 0

    # ----------------------------
    # Find Best Matching Line
    # ----------------------------

    for index, line in enumerate(lines):

        score = 0

        lower_line = line.lower()

        for word in question_words:

            if word in lower_line:

                score += 1

        if score > best_score:

            best_score = score
            best_index = index

    # ----------------------------
    # Retrieve Surrounding Context
    # ----------------------------

    start = max(
        0,
        best_index - LINES_BEFORE
    )

    end = min(
        len(lines),
        best_index + LINES_AFTER + 1
    )

    passage = "".join(
        lines[start:end]
    )

    return {
        "passage": passage,
        "debug": {
            "method": "line",
            "matching_line": best_index,
            "score": best_score,
            "start": start,
            "end": end,
        }
    }

def retrieve_passage_window(doc, question):

    with open(
        doc["text_file"],
        "r",
        encoding="utf-8"
    ) as file:

        lines = file.readlines()

    question_words = question.lower().split()

    best_window = ""
    best_score = 0
    best_start = 0

    # ----------------------------
    # Slide the Window
    # ----------------------------

    for start in range(
        0,
        len(lines),
        WINDOW_STEP
    ):

        end = min(
            len(lines),
            start + WINDOW_SIZE
        )

        window = "".join(
            lines[start:end]
        )

        lower_window = window.lower()

        score = 0

        for word in question_words:

            if word in lower_window:

                score += 1

        if score > best_score:

            best_score = score
            best_window = window
            best_start = start

    return {
        "passage": best_window,
        "debug": {
            "method": "window",
            "window_start": best_start,
            "score": best_score,
        }
    }

def retrieve_passage_embedding(doc, question):

    vector_store = load_vector_store()

    question_embedding = generate_embedding(
        question
    )

    scored_chunks = []

    for chunk in vector_store["chunks"]:

        if chunk["document"] != doc["filename"]:
            continue

        score = cosine_similarity(
            question_embedding,
            chunk["embedding"]
        )

        scored_chunks.append(
            {
                "score": score,
                "text": chunk["text"],
                "chunk_id": chunk["chunk_id"]
            }
        )

    scored_chunks.sort(
        key=lambda chunk: chunk["score"],
        reverse=True
    )

    top_chunks = scored_chunks[:TOP_K]

    top_chunks = [
        chunk
        for chunk in top_chunks
        if chunk["score"] >= CHUNK_THRESHOLD
    ]

    if not top_chunks:

        return {
            "passage": "",
            "debug": {
                "method": "embedding",
                "ranked_chunks": [],
                "ordered_chunks": []
            }
        }

    ordered_chunks = sorted(
        top_chunks,
        key=lambda chunk: chunk["chunk_id"]
    )

    debug = {
        "method": "embedding",
        "top_chunks": ordered_chunks
    }

    passage = ""

    for chunk in ordered_chunks:

        passage += (
            f"\n----- Chunk {chunk['chunk_id']} -----\n\n"
        )

        passage += chunk["text"]

        passage += "\n\n"

    return {
        "passage": passage,
        "debug": debug
    }

def retrieve_passage(doc, question):

    if RETRIEVAL_METHOD == "chunk":

        return retrieve_passage_chunk(
            doc,
            question
        )

    elif RETRIEVAL_METHOD == "line":

        return retrieve_passage_line(
            doc,
            question
        )
    
    elif RETRIEVAL_METHOD == "window":

        return retrieve_passage_window(
            doc,
            question
        )

    elif RETRIEVAL_METHOD == "embedding":

        return retrieve_passage_embedding(
            doc,
            question
        )

    else:

        raise ValueError(
            f"Unknown retrieval method: {RETRIEVAL_METHOD}"
        )