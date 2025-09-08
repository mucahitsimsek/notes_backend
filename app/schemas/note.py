from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone

class NoteCreate(BaseModel):
    title: str
    content: str
    category_id: str

class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category_id: Optional[str] = None  

class NoteOut(BaseModel):
    id: str  
    title: str
    content: str
    category_id: str       
    created_at: datetime
    updated_at: datetime
