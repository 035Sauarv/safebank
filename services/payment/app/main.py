from fastapi import FastAPI

from app.routes import router

app = FastAPI(title="Payment")
app.include_router(router)
