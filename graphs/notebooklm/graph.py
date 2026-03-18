import logging
from langgraph.graph import StateGraph, END

from graphs.notebooklm.state import NotebookLMState
from graphs.notebooklm.nodes import retrieve_context, generate_response

logger = logging.getLogger(__name__)


def build_notebooklm_graph():
    workflow = StateGraph(NotebookLMState)
    
    workflow.add_node("retrieve", retrieve_context)
    workflow.add_node("generate", generate_response)
    
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)
    
    return workflow.compile()


notebooklm_graph = build_notebooklm_graph()


def chat(query: str, chat_history: list = None) -> dict:
    logger.info(f"Chat query: {query}")
    
    initial_state = {
        "query": query,
        "context": "",
        "response": "",
        "sources": [],
        "chat_history": chat_history or [],
        "error": None
    }
    
    result = notebooklm_graph.invoke(initial_state)
    
    return {
        "response": result["response"],
        "sources": result["sources"]
    }
