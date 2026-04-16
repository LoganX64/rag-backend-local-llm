# app/routes/upload.py

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from typing import List
from app.file_manager import save_uploaded_files
from app.load_docs import build_index_for_user
from app.auth.dependencies import get_current_user

router = APIRouter()

@router.post("/upload")
async def upload_documents(
    files: List[UploadFile] = File(...),
    user=Depends(get_current_user)
):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")

    user_id = str(user["sub"])  

    try:
        # 1. Save uploaded files
        file_paths = save_uploaded_files(user_id, files)
        print(f"[DEBUG] Saved files: {file_paths}")
        # 2. Build vector index
        build_index_for_user(user_id)

        return {"status": "success", "message": f"{len(file_paths)} files uploaded and indexed."}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
