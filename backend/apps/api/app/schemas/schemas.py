from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    municipality: str = Field(min_length=1, max_length=100)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class EmailIn(BaseModel):
    email: EmailStr


class RecoveryOtpIn(BaseModel):
    email: EmailStr
    token: str = Field(min_length=6, max_length=12)
    password: str = Field(min_length=8, max_length=128)


class RecoveryRequestIn(BaseModel):
    email: EmailStr
    portal: Literal["citizen", "institution"] = "citizen"


class RecoveryLinkIn(BaseModel):
    access_token: str = Field(min_length=20, max_length=4096)
    refresh_token: str = Field(min_length=20, max_length=4096)
    password: str = Field(min_length=8, max_length=128)


class AnalyzeIn(BaseModel):
    model_config = {"str_strip_whitespace": True}
    text: str = Field(min_length=1, max_length=3000)
    channel: Literal["whatsapp", "sms", "email", "llamada", "otro"] = "otro"


class AnswerIn(BaseModel):
    option: int = Field(ge=0, le=20)


class CertIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
