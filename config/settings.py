import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    DATABASE_PATH = os.getenv("DATABASE_PATH", "database/northwind.db")
    
    # Groq models: llama-3.3-70b-versatile, llama-3.1-8b-instant, mixtral-8x7b-32768
    MODEL_NAME = "llama-3.3-70b-versatile"
    TEMPERATURE = 0
    MAX_RETRIES = 3

settings = Settings()
