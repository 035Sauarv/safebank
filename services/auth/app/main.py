from fastapi import FastAPI

from app.routes import router

app = FastAPI(title="Auth")
app.include_router(router)
