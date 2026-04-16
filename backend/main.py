"""
AI Digital Memory Vault — FastAPI Backend
Main application entry point with all API endpoints
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import uvicorn
import os
import hashlib
import uuid
from datetime import datetime

from models import Base, engine, SessionLocal, Evidence

# Create database tables
Base.metadata.create_all(bind=engine)

# Create uploads directory
os.makedirs("uploads", exist_ok=True)

app = FastAPI(
    title="AI Digital Memory Vault",
    description="API for civilian evidence upload, AI analysis, and FIR generation",
    version="1.0.0",
)

# CORS — Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Serve frontend files
# Note: This is mounted LAST so it doesn't shadow the API routes
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")


from routes import auth, evidence, alerts

# Include routers
app.include_router(auth.router)
app.include_router(evidence.router)
app.include_router(alerts.router)


# ==================== HEALTH CHECK ====================

@app.get("/")
async def root():
    return {
        "service": "AI Digital Memory Vault API",
        "version": "1.0.0",
        "status": "active",
        "endpoints": [
            "POST /auth/setup",
            "POST /evidence/upload",
            "POST /evidence/{id}/analyze",
            "GET  /evidence/{id}/timeline",
            "GET  /evidence/{id}/report",
            "POST /evidence/{id}/hash",
            "GET  /evidence/list",
            "POST /alerts/send",
        ],
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
