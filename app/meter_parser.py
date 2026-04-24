import re
from typing import Optional


def extract_meter_value(raw_text: str, min_digits: int = 1, max_digits: int = 20) -> Optional[str]:
    if not raw_text:
        return None

    cleaned = raw_text.replace(" ", "").replace("\n", "").replace("\t", "")

    # Corrections OCR fréquentes
    cleaned = (
        cleaned.replace("O", "0")
        .replace("o", "0")
        .replace("I", "1")
        .replace("l", "1")
        .replace("S", "5")
    )

    matches = re.findall(r"\d+", cleaned)

    if not matches:
        return None

    # On garde les séquences plausibles
    candidates = [m for m in matches if min_digits <= len(m) <= max_digits]

    if not candidates:
        return None

    # On prend la plus longue séquence de chiffres
    candidates.sort(key=len, reverse=True)
    return candidates[0]