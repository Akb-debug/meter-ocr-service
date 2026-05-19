from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from app.schemas import OCRResponse
from app.ocr_engine import run_ocr
from app.anomaly_router import router as anomaly_router
import os
import shutil
import uuid

app = FastAPI(
    title="Meter OCR Service",
    description="Service OCR pour lecture des relevés de compteur depuis ESP32-CAM",
    version="1.0.0"
)

app.include_router(anomaly_router)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
UPLOAD_DIR = os.path.join(PROJECT_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/")
def home():
    return {"message": "OCR service running"}


@app.get("/health")
def health():
    return {"status": "UP"}

@app.get("/")
def health_check():
    return {
        "status": "ok",
        "service": "MeterEye FastAPI"
    }

@app.post("/ocr/read-meter", response_model=OCRResponse)
async def read_meter(file: UploadFile = File(...)):
    request_id = str(uuid.uuid4())

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Le fichier doit être une image")

    extension = os.path.splitext(file.filename)[1].lower()
    if extension not in [".jpg", ".jpeg", ".png"]:
        extension = ".png"

    safe_filename = f"{request_id}{extension}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        if not os.path.exists(file_path):
            raise HTTPException(status_code=500, detail=f"Fichier non sauvegardé: {file_path}")

        if os.path.getsize(file_path) == 0:
            raise HTTPException(status_code=500, detail="Le fichier sauvegardé est vide")

        result = run_ocr(file_path)
        result["request_id"] = request_id
        result["filename"] = safe_filename

        return JSONResponse(content=result)

    except HTTPException as e:
        raise e
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "meter_value": None,
                "raw_text": None,
                "confidence": 0.0,
                "status": "ERROR",
                "message": str(e),
                "request_id": request_id,
                "filename": safe_filename
            }
        )
    finally:
        await file.close()