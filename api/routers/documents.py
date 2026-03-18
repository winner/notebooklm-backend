from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List

from services.document_store import document_store, DocumentInfo
from api.schemas import DeleteResponse

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentInfo)
async def upload_document(file: UploadFile = File(...)):
    try:
        content = await file.read()
        doc_info = document_store.upload_document(content, file.filename)
        return doc_info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{doc_id}", response_model=DeleteResponse)
async def delete_document(doc_id: str):
    success = document_store.delete_document(doc_id)
    if success:
        return DeleteResponse(success=True, message="Document deleted")
    raise HTTPException(status_code=404, detail="Document not found")


@router.get("", response_model=List[DocumentInfo])
async def list_documents():
    return document_store.list_documents()


@router.get("/{doc_id}", response_model=DocumentInfo)
async def get_document(doc_id: str):
    docs = document_store.list_documents()
    for doc in docs:
        if doc.id == doc_id:
            return doc
    raise HTTPException(status_code=404, detail="Document not found")
