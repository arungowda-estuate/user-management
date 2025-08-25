from fastapi import FastAPI

from app.routers.user import \
    router as user_router

from . import database, models

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="User Management API")

app.include_router(user_router)
