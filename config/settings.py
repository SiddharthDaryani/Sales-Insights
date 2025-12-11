import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    DATABASE_PATH = os.getenv("DATABASE_PATH", "database/northwind.db")
    MODEL_NAME = "llama-3.3-70b-versatile"   # or llama-3.1-8b-instant
    TEMPERATURE = 0
    MAX_RETRIES = 3

settings = Settings()
