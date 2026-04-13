import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    PRIMARY_MODEL = os.getenv("PRIMARY_MODEL", "mistral:latest")
    AVAILABLE_MODELS = ["mistral:latest", "deepseek-r1:7b", "gemma3:latest", "llama3:latest"]
    VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "./data/vector_db")
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1000))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 200))
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()