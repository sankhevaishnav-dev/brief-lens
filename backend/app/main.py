import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.briefs import router as briefs_router


app = FastAPI(
    title="BriefLens API",
    description="Turn vague project requests into clear project briefs.",
    version="1.0.0",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False,
    },
)

# Set FRONTEND_ORIGINS to comma-separated deployed frontend origins.
# Local Vite remains allowed by default for development.
frontend_origins = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
)
allowed_origins = [
    origin.strip().rstrip("/")
    for origin in frontend_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(briefs_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to BriefLens API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
