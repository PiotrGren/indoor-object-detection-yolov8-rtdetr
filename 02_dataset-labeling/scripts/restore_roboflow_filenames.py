import os
import re
from datetime import datetime

from PIL import Image  # pip install pillow

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Podaj te same "bazowe" katalogi co wcześniej (u Ciebie widać F105/F107 w środku).
# Skrypt będzie szukał w każdym z nich podfolderów: images/ oraz labels/
DATASET_DIRS = [
    #os.path.join(BASE_DIR, "data", "PiCamera_test1", "F105"),
    #os.path.join(BASE_DIR, "data", "PiCamera_test2", "F105"),
    os.path.join(BASE_DIR, "data", "PiCamera_test3", "F105"),
    #os.path.join(BASE_DIR, "data", "PiCamera_train", "F105"),
    #os.path.join(BASE_DIR, "data", "XTION_train", "F107"),
    #os.path.join(BASE_DIR, "data", "XTION_test1", "F107"),
    #os.path.join(BASE_DIR, "data", "XTION_test2", "F107"),
    #os.path.join(BASE_DIR, "data", "XTION_test3", "F107"),
]

# Regex: bierzemy wszystko przed "_png." i ignorujemy resztę (rf.hash + dowolne)
# np. "00000000_png.rf.2afb....jpg" -> "00000000"
# np. "F107_RGB_...-765000_png.rf.6427....jpg" -> "F107_RGB_...-765000"
RF_PATTERN = re.compile(r"^(?P<stem>.+?)_png\..+$", re.IGNORECASE)

DRY_RUN = False  # ustaw na True, jeśli chcesz najpierw tylko zobaczyć co by zrobił (bez zmian)

def ensure_unique_path(path: str) -> str:
    """Jeśli path już istnieje, dopisz _dupN przed rozszerzeniem."""
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    i = 1
    while True:
        candidate = f"{base}_dup{i}{ext}"
        if not os.path.exists(candidate):
            return candidate
        i += 1

def infer_original_stem(filename: str) -> str | None:
    """Zwraca oryginalny stem (bez rozszerzenia) albo None jeśli nie pasuje do wzorca."""
    m = RF_PATTERN.match(filename)
    if not m:
        return None
    return m.group("stem")

def convert_image_to_png(src_path: str, dst_path: str) -> None:
    """Konwersja obrazu do PNG (prawdziwa, nie zmiana rozszerzenia)."""
    with Image.open(src_path) as img:
        # Bezpiecznie: PNG nie wspiera CMYK w każdym viewerze; konwertujemy do RGB/RGBA
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")
        img.save(dst_path, format="PNG", optimize=True)

total_images_processed = 0
total_images_changed = 0
total_labels_processed = 0
total_labels_changed = 0

print("START: zmiana nazw roboflow -> oryginalne")
print("BASE_DIR:", BASE_DIR)
print("DRY_RUN:", DRY_RUN)

for dataset_dir in DATASET_DIRS:
    print(f"\n== Dataset: {dataset_dir}")

    if not os.path.isdir(dataset_dir):
        print("  ERROR: Dataset dir nie istnieje lub nie jest katalogiem – pomijam")
        continue

    images_dir = os.path.join(dataset_dir, "images")
    labels_dir = os.path.join(dataset_dir, "labels")

    # --- IMAGES ---
    print(f"\n  Przetwarzam images: {images_dir}")
    if not os.path.isdir(images_dir):
        print("    ERROR: brak katalogu images – pomijam")
    else:
        for filename in os.listdir(images_dir):
            file_lower = filename.lower()
            if not (file_lower.endswith(".jpg") or file_lower.endswith(".jpeg") or file_lower.endswith(".png")):
                continue

            total_images_processed += 1

            stem = infer_original_stem(filename)
            if stem is None:
                # jeśli to już jest oryginalny png (np. 00000000.png), ignorujemy
                continue

            src_path = os.path.join(images_dir, filename)
            dst_path = os.path.join(images_dir, f"{stem}.png")
            dst_path = ensure_unique_path(dst_path)

            print(f"    IMG: {filename}  ->  {os.path.basename(dst_path)}")
            if DRY_RUN:
                continue

            # Konwersja (nawet jeśli wejściowe ma .png po roboflow — zapisujemy jako czyste .png bez sufiksów)
            try:
                convert_image_to_png(src_path, dst_path)
                # usuwamy oryginał
                os.remove(src_path)
                total_images_changed += 1
            except Exception as e:
                print(f"    ERROR: nie udało się przekonwertować {filename}: {e}")

    # --- LABELS ---
    print(f"\n  Przetwarzam labels: {labels_dir}")
    if not os.path.isdir(labels_dir):
        print("    ERROR: brak katalogu labels – pomijam")
    else:
        for filename in os.listdir(labels_dir):
            if not filename.lower().endswith(".txt"):
                continue

            total_labels_processed += 1

            stem = infer_original_stem(filename)
            if stem is None:
                continue

            src_path = os.path.join(labels_dir, filename)
            dst_path = os.path.join(labels_dir, f"{stem}.txt")
            dst_path = ensure_unique_path(dst_path)

            print(f"    LAB: {filename}  ->  {os.path.basename(dst_path)}")
            if DRY_RUN:
                continue

            try:
                os.rename(src_path, dst_path)
                total_labels_changed += 1
            except Exception as e:
                print(f"    ERROR: nie udało się zmienić nazwy {filename}: {e}")

print("\nPODSUMOWANIE")
print(f"Images: przetworzono {total_images_processed}, zmieniono {total_images_changed}")
print(f"Labels: przetworzono {total_labels_processed}, zmieniono {total_labels_changed}")
print("Gotowe!")
