from dotenv import load_dotenv
from google import genai
from config.settings import EMBEDDING_MODEL
import os

load_dotenv()

client = genai.Client(
    api_key=os.environ.get("GOOGLE_API_KEY")
)


def generate_embedding(text):

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text
    )

    return response.embeddings[0].values