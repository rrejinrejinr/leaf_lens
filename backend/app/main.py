from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import predict, knowledge, chat
from app.config import settings
from app.database import init_db, SessionLocal
from app.models import Document
from app.services.classifier import ModelNotLoadedError, load_model
from app.utils.errors import register_error_handlers
from scripts.seed_knowledge_base import main as seed_knowledge_base


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create the database tables on startup if they do not exist

    # On ephemeral filesystems (e.g. Render free tier), the DB and FAISS
    # index reset on every restart. Re-seed automatically if empty so the
    # knowledge assistant always has data to work with.
    db = SessionLocal()
    try:
        doc_count = db.query(Document).count()
    finally:
        db.close()

    if doc_count == 0:
        print("Knowledge base is empty — seeding fact sheets...")
        seed_knowledge_base()
        print("Seeding complete.")

    try:
        load_model()  # load once at startup so /predict requests are fast
    except ModelNotLoadedError as exc:
        # The app still starts; /predict will report this error per-request
        # instead of crashing the whole server.
        print(f"Warning: model did not load at startup: {exc}")
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CORS_ORIGINS] if isinstance(settings.CORS_ORIGINS, str) else settings.cors_origins_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)
app.include_router(predict.router, prefix=settings.API_V1_PREFIX)

app.include_router(knowledge.router, prefix=settings.API_V1_PREFIX)
app.include_router(chat.router, prefix=settings.API_V1_PREFIX)

@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.APP_ENV}