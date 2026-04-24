# Meter OCR Service

A FastAPI service for extracting meter readings from images using OCR.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run the server:
   ```
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## API Usage

### Extract Meter Reading
```
POST /ocr/meter
Content-Type: multipart/form-data

Body: image file
```

**Response:**
```json
{
  "filename": "meter.jpg",
  "reading": 123.45,
  "confidence": 0.92
}
```

### Health Check
```
GET /health
```

## Project Structure
```
meter-ocr-service/
├── app/
│   ├── main.py          # FastAPI app
│   ├── schemas.py       # Pydantic models
│   ├── ocr_engine.py    # EasyOCR integration
│   ├── image_preprocessing.py  # OpenCV preprocessing
│   └── meter_parser.py  # Meter reading extraction
├── uploads/             # Uploaded images
├── requirements.txt
└── README.md
```

Docs available at `http://localhost:8000/docs`

