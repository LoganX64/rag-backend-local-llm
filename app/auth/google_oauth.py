# app/auth/google_oauth.py

from requests_oauthlib import OAuth2Session
from app.config import GOOGLE_CLIENT_ID, GOOGLE_REDIRECT_URI, SCOPE, ENV
import os

# Insecure transport for development only
if ENV == "development":
    os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

AUTH_BASE_URL = "https://accounts.google.com/o/oauth2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"

def get_google_oauth_session(state=None, token=None) -> OAuth2Session:
    """
    Returns an OAuth2Session configured for Google login.
    """
    return OAuth2Session(
        client_id=GOOGLE_CLIENT_ID,
        redirect_uri=GOOGLE_REDIRECT_URI,
        scope=SCOPE,
        state=state,
        token=token
    )