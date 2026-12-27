from fastapi import FastAPI

from app.routes import router

app = FastAPI(title="Guard")
app.include_router(router)
