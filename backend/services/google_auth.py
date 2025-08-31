
import os, json
from dotenv import load_dotenv
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request

load_dotenv()

CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/callback")
SCOPE = os.getenv("GOOGLE_PHOTOS_SCOPE", "https://www.googleapis.com/auth/photoslibrary.readonly")
TOKEN_STORE = os.getenv("TOKEN_STORE", "./tokens/user_token.json")

def _client_config():
    return {
        "web": {
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "redirect_uris": [REDIRECT_URI],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    }

def get_auth_url():
    flow = Flow.from_client_config(
        _client_config(),
        scopes=[SCOPE],
        redirect_uri=REDIRECT_URI,
    )
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent"
    )
    return auth_url

def exchange_code_for_tokens(code: str):
    os.makedirs(os.path.dirname(TOKEN_STORE), exist_ok=True)
    flow = Flow.from_client_config(
        _client_config(),
        scopes=[SCOPE],
        redirect_uri=REDIRECT_URI,
    )
    flow.fetch_token(code=code)
    creds = flow.credentials
    data = {
        "token": creds.token,
        "refresh_token": creds.refresh_token,
        "token_uri": creds.token_uri,
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "scopes": creds.scopes,
    }
    with open(TOKEN_STORE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return data

def ensure_tokens():
    if not os.path.exists(TOKEN_STORE):
        raise RuntimeError("No stored tokens. Visit /auth/login first.")
    with open(TOKEN_STORE, "r", encoding="utf-8") as f:
        data = json.load(f)
    creds = Credentials(**data)
    if not creds.valid and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_STORE, "w", encoding="utf-8") as f:
            json.dump({
                "token": creds.token,
                "refresh_token": creds.refresh_token,
                "token_uri": creds.token_uri,
                "client_id": creds.client_id,
                "client_secret": creds.client_secret,
                "scopes": creds.scopes,
            }, f, indent=2)
    return creds

def get_authorized_session():
    creds = ensure_tokens()
    service = build('photoslibrary', 'v1', credentials=creds, static_discovery=False)
    return service
