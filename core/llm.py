import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama

load_dotenv()


def get_llm() -> ChatOllama:
    return ChatOllama(
        model=os.getenv("OLLAMA_MODEL", "llama3.2:latest"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
        temperature=float(os.getenv("OLLAMA_TEMPERATURE", "0")),
        num_ctx=int(os.getenv("OLLAMA_CONTEXT_LENGTH", "8192")),
        num_predict=2048,
    )
