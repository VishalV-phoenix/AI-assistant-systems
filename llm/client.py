from dotenv import load_dotenv
from openai import OpenAI
import os

# ----------------------------
# Load Environment Variables
# ----------------------------

load_dotenv()

# ----------------------------
# LLM Client
# ----------------------------

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)