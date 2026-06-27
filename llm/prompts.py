def create_chat_prompt(
    context,
    document_context,
    user_input
):

    return f"""
{context}

{document_context}

Current User Message:
{user_input}

Instructions:

- If relevant document context is provided and it answers the user's question,
  answer primarily using that context.

- Do not invent details that are not supported by the retrieved document.

- If the document only partially answers the question,
  combine the document with your general knowledge and clearly distinguish
  what comes from the document versus your own knowledge.

- If no relevant document context is provided,
  answer normally using your general knowledge.
"""

def create_summary_prompt(
    existing_summary,
    conversation_text
):

    return f"""
Existing summary:

{existing_summary}

New conversation messages:

{conversation_text}

Create an updated summary that preserves
important facts, preferences, goals,
ongoing tasks, and context.
"""

def create_document_summary_prompt(text):

    return f"""
Summarize this document.

Focus on:
- Main topics
- Important concepts
- Key facts

Document:

{text[:15000]}
"""