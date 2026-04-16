# 📄 ParaSeek: Document Summarizer

ParaSeek is a FastAPI-based intelligent document assistant that allows users to:

✅ Upload multiple documents (PDF, DOCX)  
✅ Automatically summarize them  
✅ Ask questions and get context-aware answers  
✅ Get answers with **accurate citations** (filename, page, paragraph)  
✅ Login securely with **Google OAuth**  
✅ Ensures **session isolation** and deletes data after logout or 4 hours

---

## 🚀 Features

- 🔐 **User Login via Google OAuth**
- 📤 Upload multiple PDFs or DOCX files
- 🧠 AI summarization using open-source LLMs (TinyLlama, Falcon, etc.)
- ❓ Ask questions and get answers with source citations
- 🧹 Auto-delete user data after logout or 4 hours of inactivity
- 💡 Open-source & lightweight — runs on 8GB RAM

---

## 📁 Folder Structure

```
ParaSeek/
│
├── app/
│   ├── main.py               # FastAPI entrypoint
│   ├── load_docs.py
│   ├── generator.py
│   ├── summarizer.py
│   ├── retriever.py
│   ├── llm_loader.py
│   ├── utils.py
│   ├── file_manager.py
│   └── db/
│       ├── models.py
│       ├── sessions.py
│       └── crud.py
│
├── auth/ (under app/auth/)
├── routes/ (under app/routes/)
├── index/                # FAISS indexes per user
├── data/uploads/        # Temp uploaded files per user
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. 🔧 Install dependencies

```bash
pip install -r requirements.txt
```

### 2. 📦 Create `.env` from template

```bash
cp .env.example .env
```

Fill in:

```env
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
SECRET_KEY=your-jwt-secret
```

### 3. ▶️ Run the server

```bash
uvicorn app.main:app --reload
```

**With SSL (Recommended for OAuth):**

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --ssl-certfile=app/localhost.pem --ssl-keyfile=app/localhost-key.pem --reload
```

Visit: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🧠 Tech Stack

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL
- **Auth**: Google OAuth 2.0, python-jose
- **LLM**: SentenceTransformers, TinyLlama/Falcon
- **Vector DB**: FAISS
- **PDF Parser**: PyMuPDF
- **DOCX Parser**: python-docx

---

## 🧹 Cleanup Logic

- On **logout**, user’s uploaded files and index are deleted
- A **background task** also removes stale sessions after 4 hours

---

## 🛡️ Disclaimer

This is a prototype intended for demo and academic use. Use responsibly with sensitive documents.

---

## 📬 Contribute or Contact

PRs and issues are welcome.  
Contact: kpjitin@gmail.com
