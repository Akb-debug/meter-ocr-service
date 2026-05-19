from fastapi import APIRouter
from app.schemas import AnomalyRequest, AnomalyResult
from app.services.anomaly_detector import AnomalyDetector

router = APIRouter(prefix="/api/anomaly", tags=["Anomaly Detection"])

_detector = AnomalyDetector()


@router.get("/health")
def anomaly_health():
    return {"status": "UP", "service": "anomaly-detection"}


@router.post("/detect", response_model=AnomalyResult)
def detect_anomaly(request: AnomalyRequest) -> AnomalyResult:
    return _detector.detect(request)
