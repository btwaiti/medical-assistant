import traceback
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from auth.routes import authenticate
from docs.vectorstore import load_vectorstore
import uuid

router = APIRouter()

@router.post("/upload_docs")
async def upload_docs(
    user=Depends(authenticate),
    file: UploadFile = File(...),
    role: str = Form(...)
):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only admin can upload files")

    doc_id = str(uuid.uuid4())
    await load_vectorstore([file], role, doc_id)  # ✅ AWAIT here
    return {
        "message": f"{file.filename} uploaded successfully",
        "doc_id": doc_id,
        "accessible_to": role
    }

#additional route for testing error handling /from chatgpt
@router.post("/upload")
async def upload_document(files: List[UploadFile] = File(...), role: str = Form(...), doc_id: str = Form(...)):
    try:
        from docs.vectorstore import load_vectorstore
        return await load_vectorstore(files, role, doc_id)
    except Exception as e:
        print(f"ERROR: {e}")
        print(traceback.format_exc())
        return {"error": str(e), "traceback": traceback.format_exc()}
    
@router.get("/health-detailed")
def health_detailed():
    import os
    return {
        "GOOGLE_API_KEY": bool(os.getenv("GOOGLE_API_KEY")),
        "PINECONE_API_KEY": bool(os.getenv("PINECONE_API_KEY")),
        "MONGODB_URI": bool(os.getenv("MONGODB_URI")),
    }