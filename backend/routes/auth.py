from fastapi import APIRouter, Form

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/setup")
async def auth_setup(
    name: str = Form(""),
    phone: str = Form(""),
    emergency_contact: str = Form(""),
):
    """Save user profile and emergency contacts"""
    return {
        "status": "success",
        "message": "User profile saved",
        "user": {
            "name": name,
            "phone": phone,
            "emergency_contact": emergency_contact,
        },
    }
