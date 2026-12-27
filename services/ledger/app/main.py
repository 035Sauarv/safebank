from fastapi import FastAPI

from app.routes import router

app = FastAPI(title="Ledger")
app.include_router(router)
