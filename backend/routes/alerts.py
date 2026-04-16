from fastapi import APIRouter, Form

router = APIRouter(prefix="/alerts", tags=["alerts"])

@router.post("/send")
async def send_alert(evidence_id: str = Form("")):
    """Send emergency alert — mock response"""
    return {
        "status": "sent",
        "evidence_id": evidence_id,
        "message": "Emergency alert dispatched to nearby authorities and emergency contacts",
        "notified": ["Police Control Room", "Emergency Contact 1"],
    }
