import cv2
import numpy as np
import os


def preprocess_image(image_path: str):
    image = cv2.imread(image_path)

    if image is None:
        raise ValueError(f"OpenCV ne peut pas lire l'image: {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Réduction légère du bruit
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Binarisation automatique
    _, thresh = cv2.threshold(
        blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    kernel = np.ones((2, 2), np.uint8)

    # Nettoyage
    opened = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
    cleaned = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel)

    # Sauvegarde debug
    debug_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
    os.makedirs(debug_dir, exist_ok=True)
    debug_path = os.path.join(debug_dir, "debug_processed.png")
    cv2.imwrite(debug_path, cleaned)

    return cleaned