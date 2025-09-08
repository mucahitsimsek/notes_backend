import ssl
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pyngrok import ngrok
import uvicorn

from app.routes import auth, notes, user, category
from app.deps.exception_handler import register_exception_handlers

ssl._create_default_https_context = ssl._create_unverified_context

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("notes_backend")

app = FastAPI(title="Notes Backend")

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router)
app.include_router(notes.router)
app.include_router(user.router)
app.include_router(category.router)

# Exception handlers
register_exception_handlers(app)

# Healthcheck
@app.get("/health")
def health_check():
    return {"status": "ok"}

PORT = 8000
USE_NGROK = True

if USE_NGROK:
    public_url = ngrok.connect(PORT)
    logger.info(f"Public URL: {public_url}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)
