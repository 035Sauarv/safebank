from fastapi import FastAPI

from app.names import router as names_router
from app.routes import router

app = FastAPI(title="Payment")
app.include_router(router)
app.include_router(names_router)
