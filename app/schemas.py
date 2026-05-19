from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime


class OCRResponse(BaseModel):
    success: bool
    meter_value: Optional[str] = None
    raw_text: Optional[str] = None
    confidence: float = 0.0
    status: str
    message: str
    request_id: Optional[str] = None
    filename: Optional[str] = None


# --- Anomaly Detection schemas ---

class ConsumptionReading(BaseModel):
    timestamp: datetime
    consumption: Optional[float] = None


class AnomalyRequest(BaseModel):
    meter_id: int
    threshold: float = 2.5
    readings: List[ConsumptionReading]


class AnomalyItem(BaseModel):
    index: int
    timestamp: datetime
    consumption: float
    zscore: float
    severity: str


class AnomalyResult(BaseModel):
    meter_id: int
    status: str
    message: str
    readings_analyzed: int
    mean_consumption: Optional[float] = None
    std_consumption: Optional[float] = None
    threshold_used: Optional[float] = None
    anomalies_found: int
    anomalies: List[AnomalyItem]
    last_reading_is_anomaly: bool