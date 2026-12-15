import csv
from pathlib import Path

class CSVLoader:
    def __init__(self, root):
        self.root = Path(root)
        self.images_dir = None      # katalog z obrazami (images/ lub root)
        self.csv_path = None        # ścieżka do pliku CSV
        self.images = []            # wszystkie obrazy w katalogu
        self.rows_by_name = {}      # mapowanie: nazwa pliku -> wiersz CSV
        self.header = None
        self.class_names = []       # nazwy kolumn klas (bez width/height/relative_path)

    # --- wykrywanie układu katalogów ---
    def _find_csv_in(self, directory: Path):
        # priorytet dla labels_binary.csv, ale akceptujemy też dowolny *.csv
        if (directory / "labels_binary.csv").exists():
            return directory / "labels_binary.csv"
        csvs = sorted(directory.glob("*.csv"))
        return csvs[0] if csvs else None

    def _has_images(self, directory: Path):
        exts = (".jpg", ".jpeg", ".png")
        return any(directory.glob("*.jpg")) or any(directory.glob("*.jpeg")) or any(directory.glob("*.png"))

    def _detect_layout(self) -> bool:
        r = self.root

        # Case 1: wybrany folder to root, który ma subfolder "images"
        if (r / "images").exists():
            self.images_dir = r / "images"
            self.csv_path = self._find_csv_in(r)
            return self.csv_path is not None

        # Case 2: wybrany folder TO "images" (parent ma CSV)
        if r.name.lower() == "images" and self._has_images(r):
            parent = r.parent
            self.images_dir = r
            self.csv_path = self._find_csv_in(parent)
            return self.csv_path is not None

        # Case 3: wybrany folder zawiera obrazy bezpośrednio
        if self._has_images(r):
            self.images_dir = r
            # najpierw szukamy CSV w tym folderze
            self.csv_path = self._find_csv_in(r)
            # jeśli nie ma, sprawdzamy o poziom wyżej (jakby root/images + csv w root)
            if self.csv_path is None and r.parent is not None:
                self.csv_path = self._find_csv_in(r.parent)
            return self.csv_path is not None

        return False

    def is_valid(self):
        return self._detect_layout()

    def load(self):
        if not self._detect_layout():
            raise RuntimeError("Nie można wykryć struktury CSV dla podanego folderu.")

        # Wszystkie dostępne obrazy
        exts = (".jpg", ".jpeg", ".png")
        self.images = sorted(
            p for p in self.images_dir.iterdir()
            if p.suffix.lower() in exts
        )

        # Wczytanie CSV i zbudowanie mapy nazwa_pliku -> wiersz
        self.rows_by_name = {}
        with open(self.csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter=";")
            self.header = reader.fieldnames
            self.class_names = [
                k for k in self.header
                if k not in ("relative_path", "width", "height")
            ]
            for row in reader:
                rel = row["relative_path"]
                name = Path(rel).name   # bierzemy samą nazwę pliku
                self.rows_by_name[name] = row

    def get_labels(self, index):
        """
        Zwraca:
        - None  -> jeśli w CSV nie ma wiersza dla tego obrazu,
        - []    -> jeśli jest wiersz, ale żadna klasa nie ma '1',
        - lista nazw klas z '1' w CSV.
        """
        img = self.images[index]
        row = self.rows_by_name.get(img.name)
        if row is None:
            return None
        labels = [
            class_name
            for class_name in self.class_names
            if row.get(class_name) == "1"
        ]
        return labels

    def has_entry_for(self, img_path: str) -> bool:
        """
        Czy dla tego obrazu istnieje wiersz w CSV (nawet jeśli wszystkie klasy = 0)?
        """
        name = Path(img_path).name
        return name in self.rows_by_name
