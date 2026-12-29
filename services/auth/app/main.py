from fastapi import FastAPI

from app.passkeys import router as passkeys_router
from app.routes import router

app = FastAPI(title="Auth")
app.include_router(router)
app.include_router(passkeys_router)
