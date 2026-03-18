import os
from dotenv import load_dotenv

load_dotenv()

_setup_complete = False


def setup_langsmith(quiet: bool = False) -> bool:
    global _setup_complete

    tracing_enabled = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
    api_key = os.getenv("LANGCHAIN_API_KEY", "")
    project_name = os.getenv("LANGCHAIN_PROJECT", "notebooklm-agent")

    is_valid = tracing_enabled and api_key and api_key != "your_langsmith_api_key_here"

    if is_valid:
        if not quiet and not _setup_complete:
            print(f"LangSmith enabled: {project_name}")
        try:
            from langsmith import Client
            client = Client(api_key=api_key)
            _setup_complete = True
            return True
        except ImportError:
            if not quiet:
                print("langsmith not installed")
            return False
        except Exception as e:
            if not quiet:
                print(f"LangSmith error: {e}")
            return False
    else:
        if not quiet and not _setup_complete:
            print("LangSmith disabled")
        _setup_complete = True
        return False


def get_langsmith_url(run_id: str = None) -> str:
    project_name = os.getenv("LANGCHAIN_PROJECT", "notebooklm-agent")
    base_url = "https://smith.langchain.com/"
    if run_id:
        return f"{base_url}public/{run_id}/r"
    return f"{base_url}o/default/projects/p/{project_name}"


def is_langsmith_enabled() -> bool:
    tracing_enabled = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
    api_key = os.getenv("LANGCHAIN_API_KEY", "")
    return tracing_enabled and api_key and api_key != "your_langsmith_api_key_here"
