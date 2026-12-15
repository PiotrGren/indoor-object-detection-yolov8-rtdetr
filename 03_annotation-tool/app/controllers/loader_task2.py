from pathlib import Path

class YOLOLoader:
    def __init__(self, root):
        self.root = Path(root)
        #self.images_dir = self.root / "images"
        #self.labels_dir = self.root / "labels"
        #self.classes_path = self.root / "classes.txt"
        self.images_dir = None
        self.labels_dir = None
        self.classes_path = None
        self.images = []
        self.boxes = {}
        self.classes = []   # lista nazw klas
        
    # --- wykrywanie układu katalogów ---
    def _detect_layout(self) -> bool:
        r = self.root

        # Case 1: wybrany folder to "root", który ma subfolder "images"
        if (r / "images").exists():
            self.images_dir = r / "images"
            self.labels_dir = r / "labels"
            self.classes_path = r / "classes.txt"
            return True

        # Case 2: wybrany folder TO "images" (parent ma labels + classes)
        if r.name.lower() == "images" and (any(r.glob("*.jpg")) or any(r.glob("*jpeg")) or any(r.glob("*.png"))):
            parent = r.parent
            self.images_dir = r
            self.labels_dir = parent / "labels"
            self.classes_path = parent / "classes.txt"
            return True

        # Case 3: wybrany folder zawiera JPEG-i bezpośrednio
        if any(r.glob("*.jpg")) or any(r.glob("*.jpeg")) or any(r.glob("*.png")):
            self.images_dir = r
            self.labels_dir = r / "labels"
            self.classes_path = r / "classes.txt"
            return True

        return False

    def is_valid(self):
        return self._detect_layout()

    def load(self):
        if not self._detect_layout():
            raise RuntimeError("Nie można wykryć struktury YOLO dla podanego folderu.")

        # labels/ i classes.txt mogą nie istnieć – tworzymy
        self.labels_dir.mkdir(parents=True, exist_ok=True)

        self.images = sorted(
            p for p in self.images_dir.iterdir()
            if p.suffix.lower() in (".jpg", ".jpeg", ".png")
        )
        self.boxes = {}

        for img in self.images:
            txt = self.labels_dir / (img.stem + ".txt")
            if txt.exists():
                with open(txt, "r", encoding="utf-8") as f:
                    lines = f.read().strip().splitlines()
                self.boxes[str(img)] = [
                    list(map(float, line.split()))
                    for line in lines
                    if line.strip()
                ]
            else:
                # brak pliku = jeszcze nieanotowane; lista boxów pusta
                self.boxes[str(img)] = []

        self.load_classes()

    def load_classes(self):
        self.classes = []
        if self.classes_path.exists():
            with open(self.classes_path, "r", encoding="utf-8") as f:
                for line in f:
                    name = line.strip()
                    if name:
                        self.classes.append(name)
        else:
            # tworzymy pusty plik, żeby dataset miał kompletną strukturę
            self.classes_path.touch(exist_ok=True)

    def add_class(self, name: str) -> int:
        """Dodaj nową klasę, zwróć jej ID (index na liście)."""
        name = name.strip()
        if not name:
            return -1
        if name in self.classes:
            return self.classes.index(name)
        self.classes.append(name)
        # upewniamy się, że plik istnieje
        self.classes_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.classes_path, "a", encoding="utf-8") as f:
            f.write(name + "\n")
        return len(self.classes) - 1