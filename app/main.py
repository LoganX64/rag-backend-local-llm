# app/main.py

import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.file_manager import get_user_upload_path
from app.summarizer import generate_summary
from app.utils import load_documents_from_folder
from app.auth.dependencies import get_current_user
from app.background import start_background_cleanup
from fastapi.concurrency import run_in_threadpool
from fastapi.staticfiles import StaticFiles
from app.auth.routes import router as auth_router
from app.routes.query import router as query_router
from app.routes.upload import router as upload_router
from dotenv import load_dotenv
from app.config import FRONTEND_URL

load_dotenv()

app = FastAPI(title="ParaSeek: Document Summarizer")

app.include_router(query_router, tags=["Query"])
app.include_router(upload_router, tags=["Upload"])

# Start background cleanup thread when app starts
start_background_cleanup()
origins = [
      "https://localhost:5173",
]

# === CORS Middleware ===
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # Or http://localhost:5173 if not using HTTPS
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],  # Explicitly allow Set-Cookie
)

app.include_router(auth_router, prefix="/auth", tags=["Auth"])

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/favicon.ico")
def favicon():
    from fastapi.responses import FileResponse
    return FileResponse("static/favicon.ico")

@app.get("/")
def root():
    return {"message": "Welcome to ParaSeek – Your Document Summarizer"}


@app.get("/summary")
async def summarize_uploaded_files(
    current_user: dict = Depends(get_current_user)
):
    user_id = str(current_user["sub"])
    upload_path = get_user_upload_path(user_id)

    if not os.path.exists(upload_path):
        raise HTTPException(status_code=404, detail="No uploaded files found.")

    # 1. Load documents using utilities (supports PDF and DOCX)
    documents = await run_in_threadpool(load_documents_from_folder, upload_path)

    if not documents:
        raise HTTPException(status_code=404, detail="No valid documents (PDF/DOCX) found.")

    summaries = []
    for doc in documents:
        # 2. Generate summary for each document in a thread pool
        # generate_summary expects a list of paragraph strings, but 
        # load_documents_from_folder returns the full text. 
        # We wrap it in a list as the summarizer splits it anyway or uses it as context.
        summary_text = await run_in_threadpool(generate_summary, [doc["text"]])
        summaries.append({
            "filename": doc["filename"],
            "summary": summary_text
        })

    return {"summaries": summaries}

