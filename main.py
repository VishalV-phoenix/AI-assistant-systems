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
from config.settings import RETRIEVAL_METHOD

from colorama import (
    Fore,
    Style,
    init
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
    developer_mode = False
    init(autoreset=True)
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

            print(Fore.CYAN + "=" * 60)
            print(Fore.CYAN + "               AI ASSISTANT SYSTEMS")
            print(Fore.CYAN + "=" * 60)
            print(Fore.MAGENTA + "\nFeatures\n")

            print(Fore.GREEN + "✓ Conversation Memory")
            print(Fore.GREEN + "✓ PDF Knowledge Base")
            print(Fore.GREEN + "✓ Multiple Retrieval Methods")
            print(Fore.GREEN + "✓ Embedding Search")

            print(Fore.YELLOW + "\nCurrent Retrieval Method:")

            print(f"{RETRIEVAL_METHOD.capitalize()} Retrieval")

            print(Fore.BLUE +"\nType /help to view available commands.\n")

            print("=" * 60)
            print()

            # ----------------------------
            # Main Loop
            # ----------------------------

            while True:

                prompt_text = "You"

                if developer_mode:
                    prompt_text = "[DEV] You"

                user_input = input(Fore.CYAN + f"{prompt_text}: ")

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
                # Help
                # ----------------------------

                if user_input == "/help":

                    print(Fore.MAGENTA + "\nAvailable Commands\n")

                    print("/ingest <pdf_path>   - Add a PDF")
                    print("/listdocs            - List indexed documents")
                    print("/summarize           - Summarize conversation memory")
                    print("/dev                 - Toggle developer mode")
                    print("/help                - Show commands")
                    print("/tools               - List MCP tools")
                    print("exit                 - Exit application\n")

                    print(Fore.YELLOW + "\nCurrent Retrieval Method:")

                    print(f"{RETRIEVAL_METHOD.capitalize()} Retrieval")

                    print(Fore.MAGENTA + "\nSupported Retrieval Methods\n")

                    print("- chunk      Character-based chunk retrieval")
                    print("- line       Line retrieval with surrounding context")
                    print("- window     Sliding window retrieval")
                    print("- embedding  Vector similarity retrieval")

                    print(Fore.BLUE + "\n(Change in config/settings.py)\n")

                    continue

                # ----------------------------
                # Developer Mode
                # ----------------------------

                if user_input == "/dev":

                    developer_mode = not developer_mode

                    print(
                        f"\nDeveloper Mode: {'ON' if developer_mode else 'OFF'}\n"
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

                    print(Fore.MAGENTA + "\nAvailable MCP Tools:\n")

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

                print("\n" + "-" * 60)
                print(Fore.CYAN + "Assistant\n")
                print(assistant_reply)
                print("-" * 60 + "\n")

                if developer_mode:

                    print()
                    print(Fore.BLUE + "=" * 60)
                    print(Fore.BLUE + "Developer Information")
                    print(Fore.BLUE + "=" * 60)

                    print(Fore.MAGENTA + "\nRetrieval\n")

                    if retrieved:

                        debug = retrieved["debug"]

                        print("Status             : Retrieved")
                        print(f"Method             : {debug['method'].capitalize()}")
                        print(f"Document           : {retrieved['filename']}")

                        if debug["method"] == "embedding":

                            print(
                                f"Chunks Retrieved   : {len(debug['top_chunks'])}"
                            )

                            print(Fore.BLUE + "\nTop Retrieved Chunks\n")

                            for chunk in debug["top_chunks"]:

                                preview = (
                                    chunk["text"]
                                    .replace("\n", " ")
                                    .strip()
                                )

                                preview = preview[:100]

                                print(Fore.YELLOW +f"Chunk #{chunk['chunk_id']}")
                                print(Fore.YELLOW + f"Score   : {chunk['score']:.4f}")
                                print(f"Preview : {preview}...")

                                print("-" * 60)

                    else:

                        print("Status             : Skipped")
                        print("Reason             : General knowledge query")

                    print(Fore.MAGENTA +"\nPrompt Context\n")

                    print(
                        f"Prompt Length      : {len(prompt)} characters"
                    )

                    print(
                        f"Memory Messages    : {len(memory['messages'])}"
                    )

                    print(
                        f"Document Included  : {'Yes' if retrieved else 'No'}"
                    )

                    print("=" * 60)
                    print()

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