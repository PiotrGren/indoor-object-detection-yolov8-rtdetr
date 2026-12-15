from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QMainWindow, QListWidgetItem, QWidget, QHBoxLayout, QLabel, QVBoxLayout, QTextEdit
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from gui.detail_window import DetailWindow
from utils.image_utils import load_image_cv2
from pathlib import Path

class GalleryWindow(QMainWindow):
    def __init__(self, loader, mode="task2"):
        super().__init__()
        self.loader = loader
        self.mode = mode
        self.setWindowTitle("Galeria obrazów")

        central = QWidget()
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Lista plików
        self.list = QtWidgets.QListWidget()
        self.list.setMinimumWidth(400)

        # Podgląd i info
        right_layout = QVBoxLayout()
        self.preview = QLabel("Podgląd")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setScaledContents(True)
        self.preview.setMinimumSize(800, 500)
        
        #left_layout = QVBoxLayout()
        #left_layout.addWidget(self.list)
        
        self.btnOpen = QtWidgets.QPushButton("Otwórz")
        self.btnBack = QtWidgets.QPushButton("Powrót na start")
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self.btnOpen)
        buttons_layout.addWidget(self.btnBack)

        #left_layout.addLayout(buttons_layout)

        self.info = QTextEdit()
        self.info.setReadOnly(True)
        self.info.setFixedHeight(120)

        right_layout.addWidget(self.preview, stretch=3)
        right_layout.addWidget(self.info, stretch=1)
        right_layout.addLayout(buttons_layout)

        main_layout.addWidget(self.list, stretch=1)
        main_layout.addLayout(right_layout, stretch=2)
        #main_layout.addLayout(left_layout, stretch=1)

        central.setLayout(main_layout)
        self.setCentralWidget(central)

        for img in self.loader.images:
            item = QListWidgetItem(img.name)
            item.setData(Qt.UserRole, str(img))

            if self.mode == "task2":
                # plik etykiety dla danego obrazka
                label_path = self.loader.labels_dir / (img.stem + ".txt")
                if label_path.exists():
                    # lekko zielone tło dla obrazów z etykietami (także pustymi)
                    item.setBackground(QColor(0, 80, 0, 80))
                else:
                    # lekko czerwone tło dla jeszcze nieanotowanych
                    item.setBackground(QColor(80, 0, 0, 80))
            elif self.mode == "task1":
                # zielone jeśli jest wiersz w CSV, czerwone jeśli nie
                if self.loader.has_entry_for(str(img)):
                    item.setBackground(QColor(0, 80, 0, 80))
                else:
                    item.setBackground(QColor(80, 0, 0, 80))

            self.list.addItem(item)

        self.list.currentItemChanged.connect(self.show_preview)
        self.list.itemDoubleClicked.connect(self.open_detail)

        if self.list.count() > 0:
            self.list.setCurrentRow(0)
            
        self.btnOpen.clicked.connect(self.open_selected)
        self.btnBack.clicked.connect(self.go_back)
        
        if self.mode == "task1":
            self.btnOpen.setDisabled(True)
            self.btnOpen.setVisible(False)

    def show_preview(self, current, previous=None):
        if current is None:
            return
        path = current.data(Qt.UserRole)
        pix = load_image_cv2(path)
        if pix is None:
            self.preview.setText("Nie można wczytać obrazu")
            return
        self.preview.setPixmap(
            pix.scaled(self.preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        )

        if self.mode == "task1":
            idx = self.list.currentRow()
            labels = self.loader.get_labels(idx)

            if labels is None:
                # brak wiersza w CSV dla tego obrazu
                self.info.setPlainText("Brak informacji o wykrytych elementach.")
            else:
                if labels:
                    text = (
                        f"Liczba wykrytych obiektów: {len(labels)}\n"
                        f"Wykryte obiekty: {', '.join(labels)}"
                    )
                else:
                    text = (
                        "Liczba wykrytych obiektów: 0\n"
                        "Wykryte obiekty: brak"
                    )
                self.info.setPlainText(text)
        else:
            boxes = self.loader.boxes.get(path, [])
            self.info.setPlainText(f"Liczba obecnych obiektów (oznaczone etykiety): {len(boxes)}")

    def open_detail(self, item):
        if self.mode != "task2":
            return
        path = item.data(Qt.UserRole)
        self.detail = DetailWindow(self.loader, path)
        self.detail.annotationsSaved.connect(self.on_annotations_saved)
        self.detail.show()
        
    def open_selected(self):
        item = self.list.currentItem()
        if item:
            self.open_detail(item)

    def go_back(self):
        # na razie najprościej: po prostu zamknij okno galerii
        # (okno startowe nadal jest otwarte)
        self.close()
        
    def on_annotations_saved(self, img_path: str):
        """
        Wołane z DetailWindow po zapisaniu pliku etykiet dla danego obrazu.
        Aktualizuje tylko tło odpowiadającego elementu na liście.
        """
        if self.mode != "task2":
            return

        label_path = self.loader.labels_dir / (Path(img_path).stem + ".txt")

        for i in range(self.list.count()):
            item = self.list.item(i)
            if item.data(Qt.UserRole) == img_path:
                if label_path.exists():
                    # ma plik etykiet -> zielone tło
                    item.setBackground(QColor(0, 80, 0, 80))
                else:
                    # nadal brak pliku (raczej nie wystąpi, ale dla porządku)
                    item.setBackground(QColor(80, 0, 0, 80))
                break