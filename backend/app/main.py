import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.routes.briefs import router as briefs_router
from app.routes.conflict_review import router as conflict_review_router
from app.services import project_store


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
app.include_router(conflict_review_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to BriefLens API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    try:
        project_store.initialize_store()
    except Exception as error:
        print(f"Storage health check failed ({type(error).__name__}); details redacted.")
        raise HTTPException(status_code=503, detail="Project storage is unavailable.") from error
    return {"status": "healthy", "storage": "available"}
