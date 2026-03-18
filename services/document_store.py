import os
import uuid
import logging
from typing import List
from pypdf import PdfReader
from docx import Document as DocxDocument
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from pydantic import BaseModel

from config.settings import settings

logger = logging.getLogger(__name__)


class DocumentInfo(BaseModel):
    id: str
    filename: str
    filepath: str
    chunk_count: int


class DocumentStore:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_DIR)
        self.collection = self.chroma_client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        self.documents_meta = {}
        self._load_existing_docs()

    def _load_existing_docs(self):
        try:
            results = self.collection.get()
            if results and results["metadatas"]:
                seen = set()
                for meta in results["metadatas"]:
                    doc_id = meta.get("doc_id")
                    if doc_id and doc_id not in seen:
                        seen.add(doc_id)
                        self.documents_meta[doc_id] = DocumentInfo(
                            id=doc_id,
                            filename=meta.get("filename", "unknown"),
                            filepath=meta.get("filepath", ""),
                            chunk_count=0
                        )
        except Exception as e:
            logger.warning(f"Load existing docs error: {e}")

    def _extract_text(self, filepath: str, filename: str) -> str:
        ext = os.path.splitext(filename)[1].lower()
        
        if ext == ".pdf":
            reader = PdfReader(filepath)
            return "\n".join([page.extract_text() or "" for page in reader.pages])
        
        elif ext == ".docx":
            doc = DocxDocument(filepath)
            return "\n".join([p.text for p in doc.paragraphs])
        
        elif ext == ".txt":
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()
        
        else:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()

    def upload_document(self, file_content: bytes, filename: str) -> DocumentInfo:
        doc_id = str(uuid.uuid4())
        filepath = os.path.join(settings.UPLOAD_DIR, f"{doc_id}_{filename}")
        
        with open(filepath, "wb") as f:
            f.write(file_content)
        
        logger.info(f"Uploaded: {filename}")
        
        text = self._extract_text(filepath, filename)
        chunks = self.text_splitter.split_text(text)
        
        if chunks:
            embeddings = self.embeddings.embed_documents(chunks)
            ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
            
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=chunks,
                metadatas=[{
                    "doc_id": doc_id, 
                    "filename": filename,
                    "filepath": filepath
                } for _ in chunks]
            )
        
        doc_info = DocumentInfo(
            id=doc_id,
            filename=filename,
            filepath=filepath,
            chunk_count=len(chunks)
        )
        self.documents_meta[doc_id] = doc_info
        
        logger.info(f"Indexed {len(chunks)} chunks for {filename}")
        return doc_info

    def delete_document(self, doc_id: str) -> bool:
        results = self.collection.get(where={"doc_id": doc_id})
        if results["ids"]:
            self.collection.delete(ids=results["ids"])
        
        if doc_id in self.documents_meta:
            doc_info = self.documents_meta[doc_id]
            if os.path.exists(doc_info.filepath):
                os.remove(doc_info.filepath)
            del self.documents_meta[doc_id]
            logger.info(f"Deleted: {doc_id}")
            return True
        
        for f in os.listdir(settings.UPLOAD_DIR):
            if f.startswith(doc_id):
                os.remove(os.path.join(settings.UPLOAD_DIR, f))
                return True
        
        return False

    def list_documents(self) -> List[DocumentInfo]:
        return list(self.documents_meta.values())

    def search(self, query: str, k: int = 5) -> List[dict]:
        if self.collection.count() == 0:
            return []
        
        query_embedding = self.embeddings.embed_query(query)
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(k, self.collection.count())
        )
        
        docs = []
        for i, doc in enumerate(results["documents"][0]):
            docs.append({
                "content": doc,
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {}
            })
        
        return docs


document_store = DocumentStore()
