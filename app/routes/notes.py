from fastapi import APIRouter, Depends, Query
from app.schemas.note import NoteCreate, NoteUpdate, NoteOut
from app.deps.auth import get_current_user
from app.services import firebase_client
from app.exceptions import AppException
router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("", response_model=list[NoteOut])
def get_notes(
    user=Depends(get_current_user),
    category_id: str = Query(..., description="Category id is required"),
):
    """Get all notes belonging to the current user in the given category"""
    return firebase_client.list_notes(user["uid"], category_id)

@router.get("/{note_id}", response_model=NoteOut)
def get_note(note_id: str, user=Depends(get_current_user)):
    """Get a single note by its ID if it belongs to the current user"""
    note = firebase_client.get_note(user["uid"], note_id)
    if not note:
        raise AppException(
            status_code=404, detail="Note not found.", code="NOTE_NOT_FOUND"
        )
    return note

@router.post("", response_model=NoteOut)
def create_note(note: NoteCreate, user=Depends(get_current_user)):
    """Create a new note for the current user"""
    return firebase_client.create_note(
        user["uid"],
        note.category_id,
        note.title,
        note.content,
    )


@router.put("/{note_id}", response_model=NoteOut)
def update_note_endpoint(note_id: str, note: NoteUpdate, user=Depends(get_current_user)):
    """Update a note if it belongs to the current user"""
    updated = firebase_client.update_note(
        user["uid"],
        note_id,
        title=note.title,
        content=note.content,
        category_id=note.category_id  
    )
    if not updated:
        raise AppException(status_code=404, detail="Note not found.", code="NOTE_NOT_FOUND")
    return updated



@router.delete("/{note_id}")
def delete_note(note_id: str, user=Depends(get_current_user)):
    """Delete a note if it belongs to the current user"""
    success = firebase_client.delete_note(user["uid"], note_id)
    if not success:
        raise AppException(status_code=404, detail="Note not found.", code="NOTE_NOT_FOUND")
    return {"detail": "Note deleted successfully"}

# @router.post("/summarize")
# def summarize_note(note_content: dict, user=Depends(get_current_user)):
#     """
#     Demo AI endpoint: summarize note content
#     Request body: {"content": "long note text"}
#     """
#     content = note_content.get("content")
#     if not content:
#         raise HTTPException(status_code=400, detail="Missing 'content' in request body")
    
#     summary = ai_client.summarize_text(content)
#     return {"summary": summary}