import os
from dotenv import load_dotenv
import firebase_admin
from firebase_admin import credentials, firestore
from fastapi import HTTPException
from datetime import datetime, timezone
from fastapi import HTTPException

# -------------Load environment variables----------------
load_dotenv()
FIREBASE_CREDENTIALS = os.getenv("FIREBASE_CREDENTIALS")

# -------------Initialize Firebase SDK----------------
if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_CREDENTIALS)
    firebase_admin.initialize_app(cred)

# -------------Firestore client----------------
db = firestore.client()
notes_collection = db.collection("notes")
categories_collection = db.collection("categories")

# -------------CRUD Functions-------------

def create_note(user_id: str, category_id: str, title: str, content: str):
    category_doc = categories_collection.document(category_id).get()
    if not category_doc.exists:
        raise HTTPException(
            status_code=400,
            detail=f"Category with id '{category_id}' does not exist."
        )

    doc_ref = notes_collection.document()
    data = {
        "id": doc_ref.id,
        "user_id": user_id,
        "category_id": category_id,
        "title": title,
        "content": content,
        "created_at": firestore.SERVER_TIMESTAMP,
        "updated_at": firestore.SERVER_TIMESTAMP,
    }
    doc_ref.set(data)

    saved_doc = doc_ref.get().to_dict()
    saved_doc["created_at"] = saved_doc.get("created_at") or datetime.now(timezone.utc)
    saved_doc["updated_at"] = saved_doc.get("updated_at") or datetime.now(timezone.utc)
    return saved_doc


def list_notes(user_id: str, category_id: str):
    notes = (
        notes_collection
        .where("user_id", "==", user_id)
        .where("category_id", "==", category_id)
        .stream()
    )
    result = []
    for note in notes:
        n = note.to_dict()
        n["created_at"] = n.get("created_at") or datetime.now(timezone.utc)
        n["updated_at"] = n.get("updated_at") or datetime.now(timezone.utc)
        result.append(n)
    return result


def get_note(user_id: str, note_id: str):
    doc_ref = notes_collection.document(note_id)
    doc = doc_ref.get()
    if not doc.exists or doc.to_dict().get("user_id") != user_id:
        return None

    data = doc.to_dict()
    data["created_at"] = data.get("created_at") or datetime.now(timezone.utc)
    data["updated_at"] = data.get("updated_at") or datetime.now(timezone.utc)
    return data


def update_note(user_id: str, note_id: str, title: str = None, content: str = None, category_id: str = None):
    doc_ref = notes_collection.document(note_id)
    doc = doc_ref.get()
    if not doc.exists or doc.to_dict().get("user_id") != user_id:
        return None

    update_data = {}
    if title:
        update_data["title"] = title
    if content:
        update_data["content"] = content
    if category_id:
        category_doc = categories_collection.document(category_id).get()
        if not category_doc.exists:
            raise HTTPException(
                status_code=400,
                detail=f"Category with id '{category_id}' does not exist."
            )
        update_data["category_id"] = category_id

    if update_data:
        update_data["updated_at"] = datetime.now(timezone.utc)
        doc_ref.update(update_data)

    updated_doc = doc_ref.get().to_dict()
    updated_doc["created_at"] = updated_doc.get("created_at") or datetime.now(timezone.utc)
    updated_doc["updated_at"] = updated_doc.get("updated_at") or datetime.now(timezone.utc)
    return updated_doc



def delete_note(user_id: str, note_id: str):
    doc_ref = notes_collection.document(note_id)
    doc = doc_ref.get()
    if not doc.exists or doc.to_dict().get("user_id") != user_id:
        return False
    doc_ref.delete()
    return True


def create_category(title: str, category_code: str):
    doc_ref = categories_collection.document()
    data = {
        "category_id" : doc_ref.id,
        "title" : title,
        "category_code":category_code,
        "created_at" : firestore.SERVER_TIMESTAMP   
    }
    doc_ref.set(data)

    saved_doc = doc_ref.get()
    return saved_doc.to_dict()

def get_categories(user_id: str):
    categories = categories_collection.stream()
    result = []

    for category_doc in categories:
        data = category_doc.to_dict()
        data["id"] = category_doc.id

        notes = (
            notes_collection
            .where("category_id", "==", data["category_id"])
            .where("user_id", "==", user_id)
            .stream()
        )
        note_count = sum(1 for _ in notes)
        data["note_count"] = note_count

        result.append(data)

    return result


def get_category(category_id: str, user_id: str):
    docs = (
        categories_collection
        .where("category_id", "==", category_id)
        .stream()
    )

    for doc in docs:
        data = doc.to_dict()
        data["id"] = doc.id 

        notes = (
            notes_collection
            .where("category_id", "==", category_id)
            .where("user_id", "==", user_id)
            .stream()
        )
        note_count = sum(1 for _ in notes)

        data["note_count"] = note_count
        return data  

    return None
