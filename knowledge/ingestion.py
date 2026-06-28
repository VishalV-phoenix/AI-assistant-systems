import os

from pypdf import PdfReader

from llm.client import client
from config.settings import KNOWLEDGE_FOLDER
from knowledge.knowledge_manager import save_knowledge

from llm.embedding_client import generate_embedding
from knowledge.knowledge_manager import (
    save_knowledge,
    load_vector_store,
    save_vector_store
)
from config.settings import CHUNK_SIZE

from llm.prompts import create_document_summary_prompt

# ----------------------------
# Extract PDF Text
# ----------------------------

def extract_pdf_text(pdf_path):

    reader = PdfReader(pdf_path)

    text = ""

    for page in reader.pages:

        text += page.extract_text() + "\n"

    return text


# ----------------------------
# Generate Document Summary
# ----------------------------

def generate_document_summary(text):

    prompt = create_document_summary_prompt(
    text
)

    response = client.responses.create(
        model="openai/gpt-oss-20b",
        input=prompt
    )

    return response.output_text


# ----------------------------
# Ingest Document
# ----------------------------

def ingest_document(pdf_path, knowledge):

    if not os.path.exists(KNOWLEDGE_FOLDER):

        os.makedirs(KNOWLEDGE_FOLDER)

    filename = os.path.basename(pdf_path)

    print("Extracting text...")

    full_text = extract_pdf_text(pdf_path)

    text_filename = filename.replace(
        ".pdf",
        ".txt"
    )

    text_path = os.path.join(
        KNOWLEDGE_FOLDER,
        text_filename
    )

    with open(
        text_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(full_text)

    print("Generating summary...")

    summary = generate_document_summary(
        full_text
    )

    print("Generating summary embedding...")

    summary_embedding = generate_embedding(
        summary
    )

    knowledge["documents"] = [

        document

        for document in knowledge["documents"]

        if document["filename"] != filename

    ]

    knowledge["documents"].append(
        {
            "filename": filename,
            "summary": summary,
            "summary_embedding": summary_embedding,
            "text_file": text_path
        }
    )

    print("Generating embeddings...")

    create_embeddings(
        filename,
        full_text
    )

    save_knowledge(
        knowledge
    )

    print(
        f"{filename} added successfully."
    )

def create_chunks(text):

    chunks = []

    for i in range(0, len(text), CHUNK_SIZE):

        chunks.append(
            text[i:i + CHUNK_SIZE]
        )

    return chunks

def create_embeddings(filename, text):

    vector_store = load_vector_store()

    chunks = create_chunks(text)

    vector_store["chunks"] = [

        chunk

        for chunk in vector_store["chunks"]

        if chunk["document"] != filename

    ]

    for index, chunk in enumerate(chunks):

        print(
            f"Embedding chunk "
            f"{index + 1}/{len(chunks)}..."
        )

        try:
            embedding = generate_embedding(chunk)

        except Exception as e:
            print(
                f"Failed to embed chunk {index + 1}: {e}"
            )
            continue

        vector_store["chunks"].append(

            {
                "document": filename,

                "chunk_id": index,

                "text": chunk,

                "embedding": embedding
            }

        )

    save_vector_store(vector_store)