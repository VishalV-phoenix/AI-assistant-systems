from llm.client import client

MODEL = "openai/gpt-oss-20b"


async def generate_response(prompt: str) -> str:
    """
    Generate a response from the LLM.
    """

    response = client.responses.create(
        model=MODEL,
        input=prompt
    )

    return response.output_text