import numpy as np
import cv2
from PyQt5.QtGui import QImage, QPixmap

def load_image_cv2(path):
    # bezpieczne wczytywanie z unicode na Windows (np.fromfile + imdecode)
    try:
        data = np.fromfile(path, dtype=np.uint8)
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if img is None:
            return None
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w, ch = img.shape
        qimg = QImage(img.data, w, h, ch * w, QImage.Format_RGB888)
        return QPixmap.fromImage(qimg)
    except Exception:
        return None