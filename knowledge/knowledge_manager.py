import json

from config.settings import KNOWLEDGE_FILE

from config.settings import VECTOR_STORE_FILE

# ----------------------------
# Load Knowledge Base
# ----------------------------

def load_knowledge():

    try:

        with open(KNOWLEDGE_FILE, "r") as file:
            return json.load(file)

    except FileNotFoundError:

        return {
            "documents": []
        }


# ----------------------------
# Save Knowledge Base
# ----------------------------

def save_knowledge(knowledge):

    with open(KNOWLEDGE_FILE, "w") as file:

        json.dump(
            knowledge,
            file,
            indent=4
        )


# ----------------------------
# List Documents
# ----------------------------

def list_documents(knowledge):

    docs = knowledge["documents"]

    if not docs:

        print("No documents found.")
        return

    print("\nDocuments:\n")

    for index, doc in enumerate(docs, start=1):

        print(
            f"{index}. "
            f"{doc['filename']}"
        )

    print()


def load_vector_store():

    try:

        with open(
            VECTOR_STORE_FILE,
            "r"
        ) as file:

            return json.load(file)

    except FileNotFoundError:

        return {
            "chunks": []
        }


def save_vector_store(vector_store):

    with open(
        VECTOR_STORE_FILE,
        "w"
    ) as file:

        json.dump(
            vector_store,
            file,
            indent=4
        )