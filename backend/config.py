import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).parent / ".env")


def get_provider():
    name = os.environ.get("LLM_PROVIDER", "ollama").lower()
    if name == "gemini":
        from backend.llm.gemini import GeminiProvider
        return GeminiProvider()
    from backend.llm.ollama import OllamaProvider
    return OllamaProvider(
        model=os.environ.get("OLLAMA_MODEL", "llama3.2"),
        base_url=os.environ.get("OLLAMA_URL", "http://localhost:11434"),
    )
