from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshRequest(BaseModel):
    refresh_token: str

class LogoutRequest(BaseModel):
    refresh_token: str

class MessageResponse(BaseModel):
    message: str

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)

class ActivateRequest(BaseModel):
    token: str = Field(min_length=10)

class ResendActivationRequest(BaseModel):
    email: EmailStr

class ActivationTokenResponse(BaseModel):
    activation_token: str
    message: str ="Activation token created"