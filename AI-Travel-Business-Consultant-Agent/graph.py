
# graph.py initializes the shared Groq language model
# used by all specialized agents in the project.

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq


# Load environment variables from .env
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Check whether API key is available
if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY is missing. Please check your .env file."
    )


# Initialize the shared Groq AI model
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    max_tokens=1024,
    api_key=GROQ_API_KEY
)
