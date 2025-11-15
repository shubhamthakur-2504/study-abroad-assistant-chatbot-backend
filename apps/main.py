from fastapi import FastAPI
from .db.base import Base
from .db.session import engine
from .api.auth import router as auth_router
from .api.document import router as document_router
from .api.chat import router as chat_router
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
# create tables
Base.metadata.create_all(bind=engine)


app = FastAPI(title="Study Abroad Assistant Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CLIENT_FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# include routers
app.include_router(auth_router)
app.include_router(document_router)
app.include_router(chat_router)


@app.get("/health")
def health():
    return {"status": "ok"}