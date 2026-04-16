# app/auth/routes.py
import os
from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session
from .google_oauth import get_google_oauth_session
from app.auth.dependencies import verify_id_token, create_jwt_token, get_current_user
from app.db.sessions import SessionLocal
from app.db import crud
from app.file_manager import delete_user_files
from app.config import GOOGLE_REDIRECT_URI, GOOGLE_CLIENT_SECRET, FRONTEND_URL
IS_DEV = os.getenv("ENV") == "development"
router = APIRouter(tags=["Auth"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/login")
def login():
    oauth = get_google_oauth_session()
    authorization_url, state = oauth.authorization_url(
        "https://accounts.google.com/o/oauth2/auth",
        access_type="offline",
        prompt="select_account",
    )
    return RedirectResponse(authorization_url)

@router.get("/me")
def get_current_user_info(user: dict = Depends(get_current_user)):
    return {"email": user["email"], "sub": user["sub"]}

@router.get("/callback")
def callback(request: Request, db: Session = Depends(get_db)):
    try:
        oauth = get_google_oauth_session(state=request.query_params.get("state"))
        token = oauth.fetch_token(
            "https://oauth2.googleapis.com/token",
            client_secret=GOOGLE_CLIENT_SECRET,
            authorization_response=str(request.url),            
        )

        user_info = verify_id_token(token.get("id_token"))
        if not user_info:
            raise HTTPException(status_code=401, detail="Invalid token")

        # Create or update user
        user = crud.get_user_by_sub(db, user_info["sub"])
        if not user:
            user = crud.create_user(db, {
                "email": user_info["email"],
                "name": user_info.get("name"),
                "picture": user_info.get("picture"),
                "sub": user_info["sub"]
            })
        else:
            user = crud.update_user(db, user, {
                "name": user_info.get("name"),
                "picture": user_info.get("picture")
            })

        # Generate JWT
        jwt_token = create_jwt_token(user)

        # Set cookie and redirect to frontend
        redirect = RedirectResponse(f"{FRONTEND_URL}/chat")
        redirect.set_cookie(
            key="access-token",
            value=jwt_token,
            httponly=True,
            secure=True,  # must be False for localhost HTTP
            samesite="none",  # Use Lax instead of None
            max_age=60 * 60 * 4,
             path="/" 
        )

        # Redirect back to frontend
        return redirect

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth callback error: {str(e)}")

@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    user_id = str(user.get("sub"))
    delete_user_files(user_id)
    response = JSONResponse(content={"message": "Logout successful"})
    response.delete_cookie(
        key="access-token",
        path="/",
        httponly=True,
        secure=True,
        samesite="lax",
    )
    return response