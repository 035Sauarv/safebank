from fastapi import FastAPI

from app.company import router as company_router
from app.company_list import router as company_list_router
from app.names import router as names_router
from app.routes import router

app = FastAPI(title="Payment")
app.include_router(router)
app.include_router(names_router)
app.include_router(company_router)
app.include_router(company_list_router)
