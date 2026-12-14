"""
Campus & Lab Equipment Safety & SOP Copilot
Entry point — mounts FastAPI app and serves the frontend.
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.routes import router
import uvicorn
import os

app = FastAPI(
    title="Lab Safety Copilot",
    description="AICTE–IBM SkillsBuild 2026 — Campus & Lab Equipment Safety & SOP Copilot",
    version="1.0.0",
)

# API routes
app.include_router(router, prefix="/api")

# Serve the single-page frontend
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse("frontend/index.html")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
