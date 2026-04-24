from pydantic import BaseModel
from typing import Optional


class OCRResponse(BaseModel):
    success: bool
    meter_value: Optional[str] = None
    raw_text: Optional[str] = None
    confidence: float = 0.0
    status: str
    message: str
    request_id: Optional[str] = None
    filename: Optional[str] = None