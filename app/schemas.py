from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
import re


E164_REGEX = re.compile(r"^\+\d+$")

class WebhookPayload(BaseModel):
    message_id: str
    from_: str = Field(..., alias="from")
    to: str
    ts: str
    text: Optional[str] = None

    @validator("message_id")
    def message_id_not_empty(cls, v):
        if not v.strip():
            raise ValueError("message_id cannot be empty")
        return v

    @validator("from_", "to")
    def validate_phone(cls, v):
        if not E164_REGEX.match(v):
            raise ValueError("Invalid E.164 phone number")
        return v

    @validator("ts")
    def validate_timestamp(cls, v):
        
        datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ")
        return v

    @validator("text")
    def validate_text_length(cls, v):
        if v is not None and len(v) > 4096:
            raise ValueError("Text too long")
        return v
