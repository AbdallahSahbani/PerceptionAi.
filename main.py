from __future__ import annotations
from fastapi import FastAPI
from .routes import router
from ..db import init_db

app = FastAPI(title="Perception Intel API", version="0.1.0")
init_db()
app.include_router(router, prefix="/api")
