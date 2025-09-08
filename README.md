# 📒 Notes Backend API

Backend service for a note-taking app, built with **FastAPI** and **Firebase**.  
This project is designed as part of a case study to demonstrate backend API design, database integration, authentication, and secure access to resources.

---

## 🚀 Features
- **User Authentication** (Firebase Auth)  
- **CRUD for Notes** (Firestore)  
- **Secure Endpoints** → Only the note owner can access their notes  
- **Validation & Error Handling** with custom exception system  
- **Ngrok Integration** (optional, for testing with Flutter or external clients)  

---

## 📂 Project Structure

```bash
app/
 ├── deps/
 │    ├── auth.py              # Authentication dependency
 │    ├── exception_handler.py # Global exception handlers
 │
 ├── routes/
 │    ├── auth.py              # Auth endpoints (signup, login)
 │    ├── notes.py             # Notes endpoints (CRUD)
 │
 ├── schemas/
 │    ├── user.py              # Pydantic models for User
 │    ├── note.py              # Pydantic models for Note
 │
 ├── services/
 │    ├── firebase_client.py   # Firebase Firestore client (CRUD ops)
 │
 ├── exceptions.py             # Custom AppException class
 ├── main.py                   # FastAPI entrypoint
```
---

## 🔑 Endpoints

### Auth
- `POST /auth/signup` → Create new user  
- `POST /auth/login` → Login with email & password (returns Firebase token)  

### Notes
- `GET /notes` → List user’s notes  
- `POST /notes` → Create a note  
- `PUT /notes/{id}` → Update a note  
- `DELETE /notes/{id}` → Delete a note  

👉 All `/notes/*` endpoints are **protected** and require a valid Firebase `idToken` in the `Authorization: Bearer <token>` header.  

---

## 🛠️ Setup & Installation

1. **Clone the repo**
```bash
cd notes-backend
````

2. **Create & activate a virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate
# On Windows
# venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Create .env file**
```env
FIREBASE_CREDENTIALS=path/to/firebase_credentials.json
FIREBASE_API_KEY=your_firebase_web_api_key
```

5. **Run the app**
```bash
make run
```

6. **Optional: Expose via Ngrok**
```bash
USE_NGROK = True in `main.py`  
```
