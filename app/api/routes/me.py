from fastapi import APIRouter, Depends

from app.security.dependencies import get_current_token

router = APIRouter()

@router.get("/me")
def me(payload: dict = Depends(get_current_token)):
    return {
        "subject": payload["sub"],
        "issued_at": payload["iat"],
        "expires_at": payload["exp"],
    }
