import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api import auth, chats, idols, manager, memories, schedules
from app.core.database import DATA_DIR, PROJECT_DIR
from app.db.init_db import initialize_db

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_db()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(idols.router)
app.include_router(schedules.router)
app.include_router(auth.router)
app.include_router(memories.router)
app.include_router(manager.router)
app.include_router(chats.router)
app.mount("/profiles", StaticFiles(directory=DATA_DIR / "profiles"), name="profiles")
app.mount("/photos", StaticFiles(directory=PROJECT_DIR / "photos", check_dir=False), name="photos")


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": "요청 값이 올바르지 않습니다"})
