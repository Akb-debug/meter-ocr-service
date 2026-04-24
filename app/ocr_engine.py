import os
import pytesseract

from app.image_preprocessing import preprocess_image
from app.meter_parser import extract_meter_value

# Mets le bon chemin si nécessaire sur Windows
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def run_ocr(image_path: str):
    if not os.path.exists(image_path):
        raise ValueError(f"Image introuvable: {image_path}")

    processed = preprocess_image(image_path)

    # Tesseract doit se concentrer sur des chiffres
    config = r'--oem 1 --psm 7 -c tessedit_char_whitelist=0123456789'

    raw_text = pytesseract.image_to_string(processed, config=config)

    data = pytesseract.image_to_data(
        processed,
        config=config,
        output_type=pytesseract.Output.DICT
    )

    confidences = []
    for conf in data.get("conf", []):
        try:
            value = float(conf)
            if value >= 0:
                confidences.append(value)
        except (ValueError, TypeError):
            pass

    avg_conf = sum(confidences) / len(confidences) / 100 if confidences else 0.0
    avg_conf = round(avg_conf, 2)

    meter_value = extract_meter_value(raw_text, min_digits=1, max_digits=20)
    clean_raw_text = raw_text.strip() if raw_text else ""

    if meter_value and avg_conf >= 0.60:
        return {
            "success": True,
            "meter_value": meter_value,
            "raw_text": clean_raw_text,
            "confidence": avg_conf,
            "status": "SUCCESS",
            "message": "Lecture OCR réussie"
        }

    if meter_value:
        return {
            "success": False,
            "meter_value": meter_value,
            "raw_text": clean_raw_text,
            "confidence": avg_conf,
            "status": "LOW_CONFIDENCE",
            "message": "Valeur détectée mais confiance faible"
        }

    if clean_raw_text:
        return {
            "success": False,
            "meter_value": None,
            "raw_text": clean_raw_text,
            "confidence": avg_conf,
            "status": "INVALID_FORMAT",
            "message": "Texte détecté mais format invalide"
        }

    return {
        "success": False,
        "meter_value": None,
        "raw_text": clean_raw_text,
        "confidence": avg_conf,
        "status": "NO_TEXT",
        "message": "Aucun texte exploitable détecté"
    }