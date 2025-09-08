from fastapi import APIRouter, Depends, Query
from app.schemas.category import CategoryCreate, CategoryOut
from app.deps.auth import get_current_user
from app.services import firebase_client
from app.exceptions import AppException

router = APIRouter(prefix="/category", tags=["category"])

@router.post("", response_model=CategoryOut)
def create_category(category: CategoryCreate):
    """Create a new note for the current user"""
    return firebase_client.create_category(
        category.title,
        category.category_code
    )

@router.get("/all", response_model=list[CategoryOut])
def get_categories(user=Depends(get_current_user)):
    """Get all categories with note count for current user"""
    return firebase_client.get_categories(user_id=user["uid"])


@router.get("", response_model=CategoryOut) 
def get_category(
    category_id: str = Query(..., description="Category id is required"), 
    user=Depends(get_current_user),
):
    """Get a current category for the current user"""
    return firebase_client.get_category(category_id, user_id=user["uid"])
