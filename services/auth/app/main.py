from fastapi import FastAPI

from app.metrics import add_metrics
from app.passkeys import router as passkeys_router
from app.routes import router
from app.signatures import router as signatures_router

app = FastAPI(title="Auth")
add_metrics(app)
app.include_router(router)
app.include_router(passkeys_router)
app.include_router(signatures_router)
