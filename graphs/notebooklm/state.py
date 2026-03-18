from typing import TypedDict, List, Optional


class NotebookLMState(TypedDict):
    query: str
    context: str
    response: str
    sources: List[str]
    chat_history: Optional[List]
    error: Optional[str]
