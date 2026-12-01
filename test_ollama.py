from core.llm import get_llm

if __name__ == "__main__":
    try:
        response = get_llm().invoke("Reply exactly: Ollama connection successful")
        print(response.content)
    except Exception as exc:
        print("Ollama connection failed")
        print(type(exc).__name__, exc)
