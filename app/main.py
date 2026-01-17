from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import init_db
from app.routes.invoice import router as invoice_router
from app.routes.profile import router as profile_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="API Logic Shield Lab", version="1.0.0", lifespan=lifespan)

app.include_router(profile_router)
app.include_router(invoice_router)
