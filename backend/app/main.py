from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import predict
from app.config import settings
from app.database import init_db
from app.utils.errors import register_error_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create the database tables on startup if they do not exist
    yield


# Note: we deliberately do NOT pass debug=settings.DEBUG here. FastAPI's debug mode
# replaces our safe 500 error handler with a page that shows the full traceback.
app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)
app.include_router(predict.router, prefix=settings.API_V1_PREFIX)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.APP_ENV}