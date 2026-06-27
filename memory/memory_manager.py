import json
from datetime import datetime

from config.settings import MEMORY_FILE
from llm.client import client

from llm.prompts import create_summary_prompt

# ----------------------------
# Load Memory
# ----------------------------

def load_memory():

    try:

        with open(MEMORY_FILE, "r") as file:
            return json.load(file)

    except FileNotFoundError:

        return {
            "summary": "",
            "messages": []
        }


# ----------------------------
# Save Memory
# ----------------------------

def save_memory(memory):

    with open(MEMORY_FILE, "w") as file:
        json.dump(
            memory,
            file,
            indent=4
        )


# ----------------------------
# Create Message
# ----------------------------

def create_message(role, content):

    return {
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    }


# ----------------------------
# Build Context
# ----------------------------

def build_context(memory):

    context = ""

    if memory["summary"]:

        context += (
            f"Conversation Summary:\n"
            f"{memory['summary']}\n\n"
        )

    context += "Recent Messages:\n"

    for message in memory["messages"]:

        context += (
            f"{message['role']}: "
            f"{message['content']}\n"
        )

    return context


# ----------------------------
# Summarize Conversation
# ----------------------------

def summarize_conversation(memory):

    if not memory["messages"]:

        print("No messages to summarize.")
        return

    conversation_text = ""

    for msg in memory["messages"]:

        conversation_text += (
            f"{msg['role']}: "
            f"{msg['content']}\n"
        )

    summary_prompt = create_summary_prompt(
    memory["summary"],
    conversation_text
)

    response = client.responses.create(
        model="openai/gpt-oss-20b",
        input=summary_prompt
    )

    new_summary = response.output_text

    memory["summary"] = new_summary

    # These messages are now represented
    # by the summary, so clear them.

    memory["messages"] = []

    save_memory(memory)

    print("\nConversation summarized.\n")