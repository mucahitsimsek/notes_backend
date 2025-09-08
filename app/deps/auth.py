from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from firebase_admin import auth as firebase_auth
from firebase_admin.auth import ExpiredIdTokenError, RevokedIdTokenError, InvalidIdTokenError
from app.exceptions import AppException
from app.services.firebase_client import db

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Decode Firebase ID token, check user in Firestore, and revoke if not found"""
    token = credentials.credentials
    try:
        decoded_token = firebase_auth.verify_id_token(token)
        uid = decoded_token.get("uid")

        if not uid:
            raise AppException(status_code=401, detail="Unauthorized", code="UNAUTHORIZED")

        user_doc = db.collection("users").document(uid).get()
        if not user_doc.exists:
            firebase_auth.revoke_refresh_tokens(uid)
            raise AppException(
                status_code=401,
                detail="Unauthorized",
                code="UNAUTHORIZED"
            )

        return user_doc.to_dict()

    except ExpiredIdTokenError:
        raise AppException(status_code=401, detail="Token has expired", code="TOKEN_EXPIRED")
    except RevokedIdTokenError:
        raise AppException(status_code=401, detail="Token has been revoked", code="TOKEN_REVOKED")
    except InvalidIdTokenError:
        raise AppException(status_code=401, detail="Invalid token", code="INVALID_TOKEN")
    except Exception:
        raise AppException(status_code=401, detail="Unauthorized", code="UNAUTHORIZED")
