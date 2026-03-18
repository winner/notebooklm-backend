import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from graphs.notebooklm.state import NotebookLMState
from services.document_store import document_store
from config.settings import settings

logger = logging.getLogger(__name__)


def retrieve_context(state: NotebookLMState) -> NotebookLMState:
    logger.info(f"Retrieving context for: {state['query']}")
    
    try:
        docs = document_store.search(state["query"], k=5)
        
        if docs:
            context = "\n\n---\n\n".join([
                f"Source: {d['metadata'].get('filename', 'unknown')}\n{d['content']}" 
                for d in docs
            ])
            sources = list(set([
                d["metadata"].get("filename", "") 
                for d in docs if d["metadata"].get("filename")
            ]))
        else:
            context = "No documents found in the knowledge base."
            sources = []
        
        return {**state, "context": context, "sources": sources}
    
    except Exception as e:
        logger.error(f"Retrieve error: {e}")
        return {**state, "context": "", "sources": [], "error": str(e)}


def generate_response(state: NotebookLMState) -> NotebookLMState:
    logger.info("Generating response")
    
    if state.get("error"):
        return {**state, "response": f"Error: {state['error']}"}
    
    try:
        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            openai_api_key=settings.OPENAI_API_KEY,
            temperature=0.7
        )
        
        system_prompt = """You are a helpful assistant that answers questions based on the provided context.
Use only the information from the context to answer questions.
If the context doesn't contain relevant information, say so clearly.
Always cite which document the information comes from when possible."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Context:\n{state['context']}\n\nQuestion: {state['query']}")
        ]
        
        response = llm.invoke(messages)
        return {**state, "response": response.content}
    
    except Exception as e:
        logger.error(f"Generate error: {e}")
        return {**state, "response": f"Error generating response: {e}"}
