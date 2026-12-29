from fastapi import FastAPI

from app.passkeys import router as passkeys_router
from app.routes import router
from app.signatures import router as signatures_router

app = FastAPI(title="Auth")
app.include_router(router)
app.include_router(passkeys_router)
app.include_router(signatures_router)
