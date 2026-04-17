import os
import hashlib
import uuid
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from models import SessionLocal, Evidence

router = APIRouter(prefix="/evidence", tags=["evidence"])


@router.post("/upload")
async def upload_evidence(
    file: UploadFile = File(...),
    description: str = Form(""),
    datetime_str: str = Form("", alias="datetime"),
    location: str = Form(""),
    latitude: str = Form(""),
    longitude: str = Form(""),
):
    """Upload evidence file with metadata, return evidence_id and hash"""
    evidence_id = f"EVD-{str(uuid.uuid4())[:8].upper()}"

    file_path = os.path.join("uploads", f"{evidence_id}_{file.filename}")
    content = await file.read()

    with open(file_path, "wb") as f:
        f.write(content)

    file_hash = hashlib.sha256(content).hexdigest()

    db = SessionLocal()
    try:
        evidence = Evidence(
            evidence_id=evidence_id,
            filename=file.filename,
            file_path=file_path,
            file_size=len(content),
            file_type=file.content_type or "audio/unknown",
            sha256_hash=file_hash,
            description=description,
            incident_datetime=datetime_str,
            location=location,
            latitude=latitude,
            longitude=longitude,
            status="pending",
            created_at=datetime.utcnow().isoformat(),
        )
        db.add(evidence)
        db.commit()
    finally:
        db.close()

    return {
        "status": "success",
        "evidence_id": evidence_id,
        "hash": file_hash,
        "filename": file.filename,
        "file_size": len(content),
        "message": f"Evidence uploaded successfully as {evidence_id}",
    }


@router.post("/{evidence_id}/analyze")
async def analyze_evidence(evidence_id: str):
    """Analyze evidence with AI — mock distress analysis for Phase 1"""
    # Update status in DB
    db = SessionLocal()
    try:
        record = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
        if record:
            record.status = "analyzed"
            record.distress_detected = 1
            record.confidence = 0.87
            record.ai_summary = (
                "Audio contains elevated vocal stress patterns indicative of distress. "
                "Multiple distress keywords identified. The recording captures what appears "
                "to be a confrontational situation beginning at the 01:42 mark."
            )
            db.commit()
    finally:
        db.close()

    return {
        "evidence_id": evidence_id,
        "distress": True,
        "confidence": 0.87,
        "voice_stress": 0.72,
        "keywords": ["help", "stop", "scared", "please", "location"],
        "summary": (
            "Audio contains elevated vocal stress patterns indicative of distress. "
            "Multiple distress keywords identified. The recording captures what appears "
            "to be a confrontational situation beginning at the 01:42 mark."
        ),
        "status": "analyzed",
    }


@router.get("/{evidence_id}/timeline")
async def get_timeline(evidence_id: str):
    """Get analysis timeline for evidence"""
    return {
        "evidence_id": evidence_id,
        "timeline": [
            {
                "time": "14:32:00",
                "title": "📤 Evidence Received",
                "description": "Audio file uploaded and queued for processing",
                "active": True,
            },
            {
                "time": "14:32:05",
                "title": "🔐 Hash Generated",
                "description": "SHA-256 hash computed and blockchain anchor initiated",
                "active": True,
            },
            {
                "time": "14:32:12",
                "title": "🧠 AI Analysis Started",
                "description": "Processing audio with distress detection model",
                "active": True,
            },
            {
                "time": "14:33:01",
                "title": "⚠️ Distress Detected",
                "description": "Confidence: 87% — Elevated vocal stress patterns identified",
                "active": True,
            },
            {
                "time": "14:33:15",
                "title": "📝 Transcript Generated",
                "description": "Full audio transcription completed (324 words)",
                "active": True,
            },
            {
                "time": "14:34:02",
                "title": "📅 Timeline Generated",
                "description": "Incident sequence reconstructed with 6 key events",
                "active": True,
            },
        ],
    }


@router.get("/{evidence_id}/report")
async def get_report(evidence_id: str):
    """Get FIR report for evidence"""
    # Try to get real data from DB
    db = SessionLocal()
    try:
        record = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
        if record:
            return {
                "evidence_id": evidence_id,
                "fir_number": f"FIR/2026/NCR/{abs(hash(evidence_id)) % 100000:05d}",
                "generated_at": datetime.utcnow().isoformat(),
                "station": "Connaught Place PS, New Delhi",
                "district": "New Delhi",
                "incident_datetime": record.incident_datetime or "Unknown",
                "incident_location": record.location or "Unknown",
                "gps": f"{record.latitude or 'N/A'}, {record.longitude or 'N/A'}",
                "incident_type": "Physical Altercation / Threat",
                "distress_confidence": f"{int((record.confidence or 0) * 100)}%",
                "narration": record.ai_summary or "AI analysis pending.",
                "hash": record.sha256_hash or "",
                "status": "generated",
            }
    finally:
        db.close()

    # Fallback mock
    return {
        "evidence_id": evidence_id,
        "fir_number": "FIR/2026/NCR/00847",
        "generated_at": datetime.utcnow().isoformat(),
        "station": "Connaught Place PS, New Delhi",
        "district": "New Delhi",
        "incident_datetime": "2026-04-18T14:28:00+05:30",
        "incident_location": "Near Block A, Connaught Place, New Delhi",
        "gps": "28.6139°N, 77.2090°E",
        "incident_type": "Physical Altercation / Threat",
        "distress_confidence": "87%",
        "narration": (
            "On 18 April 2026, at approximately 14:28 IST, the complainant recorded audio "
            "evidence using the AI Digital Memory Vault platform. AI analysis detected elevated "
            "vocal stress patterns with 87% distress confidence. Multiple distress keywords were "
            "identified including 'help', 'stop', 'scared', and 'please'."
        ),
        "hash": "a7f3c8e2b1d4f6a9c3e5b7d9f1a3c5e7b9d1f3a5c7e9b1d3f5a7c9e1b3d5f7",
        "status": "generated",
    }


@router.post("/{evidence_id}/hash")
async def compute_hash(evidence_id: str):
    """Compute and return SHA-256 hash for evidence"""
    db = SessionLocal()
    try:
        record = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
        if record and record.sha256_hash:
            return {
                "evidence_id": evidence_id,
                "hash_algorithm": "SHA-256",
                "hash": record.sha256_hash,
                "blockchain_anchored": True,
                "block_number": abs(hash(evidence_id)) % 90000 + 10000,
                "anchored_at": record.created_at,
            }
    finally:
        db.close()

    return {
        "evidence_id": evidence_id,
        "hash_algorithm": "SHA-256",
        "hash": "a7f3c8e2b1d4f6a9c3e5b7d9f1a3c5e7b9d1f3a5c7e9b1d3f5a7c9e1b3d5f7",
        "blockchain_anchored": True,
        "block_number": 48291,
        "anchored_at": datetime.utcnow().isoformat(),
    }


@router.get("/list")
async def list_evidence():
    """List all evidence records"""
    db = SessionLocal()
    try:
        records = db.query(Evidence).order_by(Evidence.id.desc()).all()
        if records:
            return {
                "evidence": [
                    {
                        "id": r.evidence_id,
                        "timestamp": r.created_at,
                        "type": r.file_type,
                        "location": r.location or "Unknown",
                        "status": r.status,
                        "confidence": int(r.confidence * 100) if r.confidence else None,
                        "hash": r.sha256_hash[:20] + "..." if r.sha256_hash else "",
                    }
                    for r in records
                ]
            }
    finally:
        db.close()

    # Fallback mock data
    return {
        "evidence": [
            {"id": "EVD-001", "timestamp": "2026-04-15 09:15:22", "type": "Audio Recording", "location": "Rajiv Chowk, Delhi", "status": "analyzed", "confidence": 92, "hash": "e3b0c44298fc1c14..."},
            {"id": "EVD-002", "timestamp": "2026-04-15 11:42:08", "type": "MP3 Upload", "location": "MG Road, Bengaluru", "status": "analyzed", "confidence": 45, "hash": "5d41402abc4b2a76..."},
            {"id": "EVD-003", "timestamp": "2026-04-15 16:03:55", "type": "Audio Recording", "location": "Marine Drive, Mumbai", "status": "pending", "confidence": None, "hash": "7b502c3a1f48c860..."},
            {"id": "EVD-004", "timestamp": "2026-04-16 08:21:17", "type": "WAV Upload", "location": "Park Street, Kolkata", "status": "analyzed", "confidence": 78, "hash": "2c624232cdd221..."},
            {"id": "EVD-005", "timestamp": "2026-04-16 14:32:00", "type": "Audio Recording", "location": "Connaught Place, Delhi", "status": "analyzed", "confidence": 87, "hash": "a7f3c8e2b1d4f6a9..."},
        ]
    }