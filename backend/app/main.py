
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
        "logs": False
    }
)


# Allow our React frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(briefs_router)
@app.get("/")
def home():
    return {
        "message": "Welcome to BriefLens API",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
