# app/auth/dependencies.py

from fastapi import Depends, HTTPException, Request
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from app.config import JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXP_HOURS, GOOGLE_CLIENT_ID

def create_jwt_token(user: Any) -> str:
    to_encode = {
        "sub": user.sub,
        "email": user.email,
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXP_HOURS)
    }
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

def verify_id_token(id_token: str) -> Optional[Dict[str, Any]]:
    from google.oauth2 import id_token as google_id_token
    from google.auth.transport import requests as google_requests

    try:
        result = google_id_token.verify_oauth2_token(
            id_token,
            google_requests.Request(),
            GOOGLE_CLIENT_ID
        )
        return result
    except Exception:
        return None

def get_current_user(request: Request) -> dict:
    token = request.cookies.get("access-token")
    if not token:
        raise HTTPException(status_code=401, detail="Authentication token missing.")

    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except JWTError:
        raise HTTPException(status_code=403, detail="Invalid token.")
