from fastapi import APIRouter, Depends
from app.schemas.user import UserMeOut
from app.services.firebase_client import db
from app.deps.auth import get_current_user  
from app.exceptions import AppException

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=UserMeOut)
def get_me(decoded_token: dict = Depends(get_current_user)):
    uid = decoded_token.get("uid")
    if not uid:
        raise AppException(status_code=401, detail="Invalid token", code="INVALID_UID")

    user_doc = db.collection("users").document(uid).get()
    if not user_doc.exists:
        raise AppException(status_code=404, detail="User not found in database", code="USER_NOT_FOUND")

    user_data = user_doc.to_dict()
    return UserMeOut(
        uid=user_data["uid"],
        email=user_data["email"],
        username=user_data["username"],
    )
