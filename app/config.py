# app/config.py

import os
from datetime import timedelta
import torch
from dotenv import load_dotenv

load_dotenv()

# JWT Configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not JWT_SECRET_KEY:
    raise ValueError("JWT_SECRET_KEY environment variable is not set")
JWT_ALGORITHM = "HS256"
JWT_EXP_HOURS = 4

# Google OAuth Configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
if not GOOGLE_CLIENT_ID:
    raise ValueError("GOOGLE_CLIENT_ID environment variable is not set")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
if not GOOGLE_CLIENT_SECRET:
    raise ValueError("GOOGLE_CLIENT_SECRET environment variable is not set")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")
if not GOOGLE_REDIRECT_URI:
    raise ValueError("GOOGLE_REDIRECT_URI environment variable is not set")
SCOPE = ["openid", "https://www.googleapis.com/auth/userinfo.email", 
         "https://www.googleapis.com/auth/userinfo.profile"]


# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

# Frontend Configuration
FRONTEND_URL = os.getenv("FRONTEND_URL")

# Updated: Added COOKIE_DOMAIN
COOKIE_DOMAIN = os.getenv("COOKIE_DOMAIN", "localhost")

# File System Configuration
UPLOADS_DIR = os.getenv("UPLOADS_DIR", "uploads")
INDEX_DIR = os.getenv("INDEX_DIR", "index")

# Model Configuration
MODEL_ID = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
EMBED_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
MAX_SUMMARY_PARAGRAPHS = 10
CLEANUP_INTERVAL_SECONDS = 4 * 60 * 60  
EXPIRY_DURATION = timedelta(hours=4)

# Threading Configuration
NUM_THREADS = int(os.getenv("NUM_THREADS", "8"))
if NUM_THREADS <= 0:
    raise ValueError("NUM_THREADS must be a positive integer")


# Set threading environment variables
torch.set_num_threads(NUM_THREADS)
for env_var in [
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "TORCH_NUM_THREADS"
]:
    os.environ[env_var] = str(NUM_THREADS)


# Retrieval Configuration
TOP_K_CHUNKS = 8
RELEVANCE_THRESHOLD = 0.1

# OAuth Development Environment
ENV = os.getenv("ENV", "development")
if ENV != "development" and os.getenv("OAUTHLIB_INSECURE_TRANSPORT"):
    raise ValueError("OAUTHLIB_INSECURE_TRANSPORT must not be enabled in production")