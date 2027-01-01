from fastapi import FastAPI

from app.metrics import add_metrics
from app.routes import router

app = FastAPI(title="Guard")
add_metrics(app)
app.include_router(router)
