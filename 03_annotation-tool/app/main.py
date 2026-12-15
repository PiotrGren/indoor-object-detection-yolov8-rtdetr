import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox
from gui.main_window import Ui_MainWindow
from gui.gallery_window import GalleryWindow
from controllers.loader_task1 import CSVLoader
from controllers.loader_task2 import YOLOLoader

class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.ui.btnTask1.clicked.connect(self.load_task1)
        self.ui.btnTask2.clicked.connect(self.load_task2)

    def load_task1(self):
        folder = QFileDialog.getExistingDirectory(self, "Wybierz folder z danymi (Zadanie 1 - CSV)")
        if not folder:
            return
        loader = CSVLoader(folder)
        if not loader.is_valid():
            QMessageBox.warning(self, "Błąd", "Nie znaleziono pliku labels_binary.csv w wybranym folderze.")
            return
        loader.load()
        self.gallery = GalleryWindow(loader, mode="task1")
        self.gallery.show()

    def load_task2(self):
        folder = QFileDialog.getExistingDirectory(self, "Wybierz folder z danymi (Zadanie 2 - YOLO)")
        if not folder:
            return
        loader = YOLOLoader(folder)
        if not loader.is_valid():
            QMessageBox.warning(self, "Błąd", "Wybrany folder nie wygląda na zbiór obrazów (brak plików .jpg).")
            return
        loader.load()
        self.gallery = GalleryWindow(loader, mode="task2")
        self.gallery.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    try:
        with open("assets/style.qss", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except Exception:
        pass
    window = MainApp()
    window.show()
    sys.exit(app.exec_())
