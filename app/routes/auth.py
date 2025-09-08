import os
from fastapi import APIRouter, Depends
from app.schemas.user import UserCreate, UserLogin, UserOut
import firebase_admin
from firebase_admin import auth, firestore
import httpx
from app.exceptions import AppException
from app.services.firebase_client import db 
from app.deps.auth import get_current_user  

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup", response_model=UserOut)
def signup(user: UserCreate):
    try:
        user_record = auth.create_user(email=user.email, password=user.password)

        
        users_collection = db.collection("users") 
        users_collection.document(user_record.uid).set({
            "uid": user_record.uid,
            "email": user.email,
            "username": user.username, 
            "created_at": firestore.SERVER_TIMESTAMP,
        })

        FIREBASE_API_KEY = os.getenv("FIREBASE_API_KEY")
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
        payload = {
            "email": user.email,
            "password": user.password,
            "returnSecureToken": True,
        }
        resp = httpx.post(url, json=payload)
        if resp.status_code != 200:
            error_msg = resp.json().get("error", {}).get("message", "Signup succeeded but token request failed")
            raise AppException(status_code=500, detail=error_msg, code="TOKEN_FETCH_FAILED")
        
        auth_data = resp.json()
        return {
            "uid": user_record.uid,
            "email": user.email,
            "username": user.username,
            "token": auth_data["idToken"],
            "refreshToken": auth_data["refreshToken"]
        }

    except firebase_admin._auth_utils.EmailAlreadyExistsError:
        raise AppException(status_code=400, detail="Email already exists.", code="EMAIL_EXISTS")
    except Exception as e:
        raise AppException(status_code=500, detail=str(e), code="SIGNUP_FAILED")



@router.post("/login")
def login(user: UserLogin):
    """Sign in user via Firebase REST API only if user exists in Firestore"""
    FIREBASE_API_KEY = os.getenv("FIREBASE_API_KEY")
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
    payload = {
        "email": user.email,
        "password": user.password,
        "returnSecureToken": True,
    }

    resp = httpx.post(url, json=payload)
    if resp.status_code != 200:
        error_msg = resp.json().get("error", {}).get("message", "Login failed")
        raise AppException(status_code=401, detail=error_msg, code="LOGIN_FAILED")
    
    authData = resp.json()  
    uid = authData["localId"]
    user_doc = db.collection("users").document(uid).get()
    if not user_doc.exists:
        raise AppException(
            status_code=403,
            detail="User not registered in the database.",
            code="USER_NOT_FOUND"
        )
    return {
        "token": authData["idToken"],
        "refreshToken": authData["refreshToken"],
        "uid": uid,
        "username": user_doc.to_dict().get("username"),
    }


@router.post("/logout")
def logout(current_user: dict = Depends(get_current_user)):
    """
    Logout user by invalidating tokens on client side.
    Firebase doesn't have a server-side logout, so we can optionally revoke refresh tokens.
    """
    try:
        from firebase_admin import auth
        auth.revoke_refresh_tokens(current_user["uid"])

        return {"detail": "User logged out successfully."}
    except Exception as e:
        raise AppException(status_code=500, detail=str(e), code="LOGOUT_FAILED")