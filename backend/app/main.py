import socketio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import Base, engine
from .routers import interview
from .sockets import sio

# Create tables on startup. For a real production setup, swap this for
# Alembic migrations — fine for this project's scope.
Base.metadata.create_all(bind=engine)

fastapi_app = FastAPI(title="AI Coding Interview Platform API")

fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

fastapi_app.include_router(interview.router, prefix="/api")


@fastapi_app.get("/health")
def health():
    return {"status": "ok"}


@fastapi_app.get("/")
def root():
    return {"message": "AI Coding Interview Platform API. See /health and /api/*."}


# Mount Socket.IO and FastAPI behind a single ASGI app. This is what Render
# (and uvicorn locally) should point at: `uvicorn app.main:app`.
app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app, socketio_path="socket.io")
