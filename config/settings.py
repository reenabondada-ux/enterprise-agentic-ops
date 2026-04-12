import os
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL")
DATABASE_URL = os.getenv("DATABASE_URL")
RAG_API_URL = os.getenv("RAG_API_URL", "http://localhost:8000")

if not API_URL:
    raise ValueError("API_URL is not set in the environment or .env file")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not set in the environment or .env file")
