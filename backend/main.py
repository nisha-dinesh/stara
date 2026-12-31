
from fastapi import FastAPI

app = FastAPI(
    title="Stara API",
    description="Engineering Operations Intelligence Platform",
    version="0.1.0"
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "stara-backend"
    }
