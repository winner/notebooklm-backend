import pytest
from graphs.notebooklm.state import NotebookLMState
from graphs.notebooklm.graph import notebooklm_graph


def test_state_structure():
    state = NotebookLMState(
        query="test",
        context="",
        response="",
        sources=[],
        chat_history=[],
        error=None
    )
    assert state["query"] == "test"
    assert state["sources"] == []


def test_graph_exists():
    assert notebooklm_graph is not None


def test_graph_invoke():
    initial_state = {
        "query": "What is AI?",
        "context": "",
        "response": "",
        "sources": [],
        "chat_history": [],
        "error": None
    }
    
    result = notebooklm_graph.invoke(initial_state)
    
    assert "response" in result
    assert "sources" in result
    assert "context" in result
