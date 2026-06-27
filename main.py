from memory.memory_manager import (
    load_memory,
    save_memory,
    build_context,
    create_message,
    summarize_conversation
)

from knowledge.knowledge_manager import (
    load_knowledge,
    list_documents
)

from knowledge.ingestion import (
    ingest_document
)

from knowledge.retrieval import (
    retrieve_context,
    build_document_context
)

from llm.chat import generate_response

from llm.prompts import create_chat_prompt

import asyncio


from mcp import ClientSession
from mcp.client.stdio import (
    stdio_client,
    StdioServerParameters,
)

# ----------------------------
# Retrieval Decision
# ----------------------------

def should_retrieve(user_input: str) -> bool:
    """
    Decide whether document retrieval is needed.
    """

    query = user_input.lower()

    # Questions that obviously do NOT need RAG
    skip_words = [
        "calculate",
        "+",
        "-",
        "*",
        "/",
        "hello",
        "hi",
        "hey",
        "thanks",
        "thank you",
        "who are you",
        "your name",
        "joke",
    ]

    for word in skip_words:
        if word in query:
            return False

    return True

async def main():

    # ----------------------------
    # Startup
    # ----------------------------

    memory = load_memory()
    knowledge = load_knowledge()

    # ---------------------------------
    # MCP Prototype
    #
    # The application connects to an MCP
    # server and discovers available tools.
    #
    # Automatic tool execution is currently
    # disabled.
    # ---------------------------------

    server_params = StdioServerParameters(
        command="python",
        args=["mcp_servers/calculator_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()

            print("✅ MCP Connected")
            print(f"Loaded {len(tools.tools)} MCP tools\n")

            print("CLI Chatbot")
            print("Commands:")
            print("/summarize")
            print("/ingest <pdf_path>")
            print("/listdocs")
            print("/tools")
            print("exit\n")

            # ----------------------------
            # Main Loop
            # ----------------------------

            while True:

                user_input = input("You: ")

                # ----------------------------
                # Exit
                # ----------------------------

                if user_input.lower() == "exit":
                    break

                # ----------------------------
                # Ingest PDF
                # ----------------------------

                if user_input.startswith("/ingest "):

                    pdf_path = (
                        user_input.replace(
                            "/ingest ",
                            ""
                        ).strip()
                    )

                    ingest_document(
                        pdf_path,
                        knowledge
                    )

                    continue

                # ----------------------------
                # List Documents
                # ----------------------------

                if user_input == "/listdocs":

                    list_documents(
                        knowledge
                    )

                    continue

                # ----------------------------
                # Summarize Memory
                # ----------------------------

                if user_input.lower() == "/summarize":

                    summarize_conversation(
                        memory
                    )

                    continue

                if user_input == "/tools":

                    print("\nAvailable MCP Tools:\n")

                    for tool in tools.tools:
                        print(f"- {tool.name}")

                    print()

                    continue

                # ----------------------------
                # Build Memory Context
                # ----------------------------

                context = build_context(
                    memory
                )

                # ----------------------------
                # Retrieve Knowledge
                # ----------------------------

                if should_retrieve(user_input):

                    retrieved = retrieve_context(
                        user_input,
                        knowledge
                    )

                    document_context = build_document_context(
                        retrieved
                    )

                else:

                    retrieved = None
                    document_context = ""


                # ----------------------------
                # Final Prompt
                # ----------------------------

                prompt = create_chat_prompt(
                    context,
                    document_context,
                    user_input
                )

                # ----------------------------
                # LLM Call
                # ----------------------------

                assistant_reply = await generate_response(prompt)

                print(f"\nBot: {assistant_reply}\n")

                # ----------------------------
                # Save Conversation
                # ----------------------------

                memory["messages"].append(
                    create_message(
                        "user",
                        user_input
                    )
                )

                memory["messages"].append(
                    create_message(
                        "assistant",
                        assistant_reply
                    )
                )

                save_memory(memory)

if __name__ == "__main__":
    asyncio.run(main())