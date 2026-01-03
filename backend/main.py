from fastapi import FastAPI
from api.routes import router as api_router

app = FastAPI(title="Sentiment Analytics Platform")

# REST routes
app.include_router(api_router)

# 🔴 THIS LINE IS NON-NEGOTIABLE
