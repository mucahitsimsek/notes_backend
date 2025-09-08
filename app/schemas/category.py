from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CategoryCreate(BaseModel):
    title: str
    category_code: str

class CategoryOut(BaseModel):
    category_id: str
    title: str
    category_code: str
    created_at: datetime
    note_count: Optional[int] = None  


    class Config:
        orm_mode = True
        populate_by_name = True
        alias_generator = lambda field: ''.join(
            word.capitalize() if i else word
            for i, word in enumerate(field.split('_'))
        )
