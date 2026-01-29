from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
import secrets

ALGORITHM = "HS256"

def create_access_token(subject: str, secret_key: str, expires_minutes: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=expires_minutes)).timestamp()),
    }
    return jwt.encode(payload, secret_key, algorithm=ALGORITHM)

def decode_token(token: str, secret_key: str) -> dict:
    try:
        return jwt.decode(token, secret_key, algorithms=[ALGORITHM])
    except JWTError:
        raise ValueError("Invalid token")


def create_refresh_token() -> str:
    return secrets.token_urlsafe(48)

def create_activation_token() -> str:
    return secrets.token_urlsafe(48)