from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    phone: str
    full_name: str
    email: Optional[str] = None
    pin: str

class UserLogin(BaseModel):
    phone: str
    otp: str
    pin: str

class UserResponse(BaseModel):
    id: int
    phone: str
    full_name: str
    email: Optional[str]
    is_active: bool

class OTPRequest(BaseModel):
    phone: str

class OTPVerify(BaseModel):
    phone: str
    otp: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse