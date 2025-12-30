from fastapi import FastAPI
from api.routes import router
from models.database import init_db

app = FastAPI(title="Sentiment Analytics Platform")

@app.on_event("startup")
async def startup():
    await init_db()

app.include_router(router)
