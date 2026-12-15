from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QListWidget, QLabel, QMessageBox,
    QDialog, QDialogButtonBox, QComboBox, QLineEdit, QFormLayout
)
from PyQt5.QtCore import Qt, pyqtSignal
from widgets.image_viewer import ImageViewer
from utils.image_utils import load_image_cv2
from controllers.annotation_editor import AnnotationEditor


class ClassSelectDialog(QDialog):
    
    
    def __init__(self, classes, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Wybierz klasę")
        self.resize(420, 180)
        self.selected_id = None
        self.new_name = None

        layout = QVBoxLayout()
        form = QFormLayout()

        self.combo = QComboBox()
        self.combo.addItems(classes)
        self.combo.addItem("➕ Nowa klasa...")
        form.addRow("Klasa:", self.combo)

        self.editNew = QLineEdit()
        self.editNew.setPlaceholderText("Nazwa nowej klasy")
        self.editNew.setEnabled(False)
        form.addRow("Nowa klasa:", self.editNew)

        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

        self.combo.currentIndexChanged.connect(self.on_combo_changed)
        self.on_combo_changed(self.combo.currentIndex())

    def on_combo_changed(self, idx):
        # ostatnia pozycja = "Nowa klasa"
        if idx == self.combo.count() - 1:
            self.editNew.setEnabled(True)
            self.editNew.setFocus()
        else:
            self.editNew.setEnabled(False)
            self.editNew.clear()

    def get_result(self):
        if self.result() != QDialog.Accepted:
            return None, None

        idx = self.combo.currentIndex()
        last = self.combo.count() - 1
        
        if idx == last:
            name = self.editNew.text().strip()
            if not name:
                return None, None
            return None, name
        else:
            # istniejąca
            return idx, None


class DetailWindow(QMainWindow):
    annotationsSaved = pyqtSignal(str)
    
    def __init__(self, loader, img_path):
        super().__init__()
        self.loader = loader
        self.img_path = img_path
        self.setWindowTitle(f"Edytor anotacji - {img_path}")

        self.editor = AnnotationEditor(loader)
        self.editor.start_edit(img_path)
        
        self.classes = self.loader.classes

        central = QWidget()
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Viewer
        self.viewer = ImageViewer()
        pix = load_image_cv2(img_path)
        self.viewer.set_image(pix)
        self.viewer.setFixedSize(pix.size())
        self.viewer.set_boxes(self.loader.boxes.get(img_path, []))
        self.viewer.set_classes(self.classes)

        # Sidebar
        sidebar = QVBoxLayout()
        sidebar.setSpacing(8)

        """self.lblClasses = QLabel("Klasa (ID):")
        self.inputClass = QLineEdit()
        self.inputClass.setPlaceholderText("np. 0, 1, 2...")

        self.btnAdd = QPushButton("Tryb: dodawanie boxa")
        self.btnDelete = QPushButton("Usuń zaznaczony box")
        self.btnUndo = QPushButton("Cofnij zmiany")
        self.btnAccept = QPushButton("Zapisz do pliku")

        self.listBoxes = QListWidget()

        sidebar.addWidget(self.lblClasses)
        sidebar.addWidget(self.inputClass)
        sidebar.addWidget(self.btnAdd)
        sidebar.addWidget(self.btnDelete)
        sidebar.addWidget(self.btnUndo)
        sidebar.addWidget(self.btnAccept)
        sidebar.addWidget(self.listBoxes, stretch=1)"""
        
        self.btnDraw = QPushButton("Rysowanie")
        self.btnDelete = QPushButton("Usuń zaznaczony box")
        self.btnUndo = QPushButton("Cofnij zmiany")
        self.btnAccept = QPushButton("Zaakceptuj")

        self.listBoxes = QListWidget()

        sidebar.addWidget(self.btnDraw)
        sidebar.addWidget(self.btnDelete)
        sidebar.addWidget(self.btnUndo)
        sidebar.addWidget(self.btnAccept)
        sidebar.addWidget(self.listBoxes, stretch=1)
        
        sidebar_widget = QWidget()
        sidebar_widget.setLayout(sidebar)
        sidebar_widget.setMinimumWidth(260)

        main_layout.addWidget(self.viewer, stretch=3)
        main_layout.addWidget(sidebar_widget)

        central.setLayout(main_layout)
        self.setCentralWidget(central)
        self.adjustSize()
        self.setFixedSize(self.size())

        # Sygnaly
        self.refresh_list()
        self.btnDraw.clicked.connect(self.enable_draw_mode)
        self.viewer.boxAdded.connect(self.on_box_drawn)
        self.viewer.boxSelected.connect(self.select_box_from_viewer)
        self.btnDelete.clicked.connect(self.delete_box)
        self.btnUndo.clicked.connect(self.undo)
        self.btnAccept.clicked.connect(self.accept)
        self.listBoxes.currentRowChanged.connect(self.on_list_selection_changed)
        """self.btnAdd.clicked.connect(self.enable_add_mode)
        self.viewer.boxAdded.connect(self.add_box)
        self.viewer.boxSelected.connect(self.select_box_from_viewer)
        self.btnDelete.clicked.connect(self.delete_box)
        self.btnUndo.clicked.connect(self.undo)
        self.btnAccept.clicked.connect(self.accept)
        self.listBoxes.currentRowChanged.connect(self.on_list_selection_changed)"""

    def refresh_list(self):
        self.listBoxes.clear()
        for i, box in enumerate(self.loader.boxes.get(self.img_path, [])):
            cls_id = int(box[0])
            self.listBoxes.addItem(f"[{i}] class={cls_id}, cx={box[1]:.2f}, cy={box[2]:.2f}")

    def enable_draw_mode(self):
        # tylko przełącz viewer w tryb rysowania – klasa wybierana będzie po narysowaniu
        self.viewer.enable_add_mode()

    """def enable_add_mode(self):
        cls_text = self.inputClass.text().strip()
        if not cls_text.isdigit():
            QMessageBox.warning(self, "Błąd", "Podaj poprawne ID klasy (liczba całkowita).")
            return
        self.viewer.set_current_class(int(cls_text))
        self.viewer.enable_add_mode()

    def add_box(self, box):
        # box = [class_id, cx, cy, w, h]
        self.loader.boxes[self.img_path].append(box)
        self.viewer.set_boxes(self.loader.boxes[self.img_path])
        self.refresh_list()"""
        
    def on_box_drawn(self, cx, cy, w, h):
        """
        Wywoływane po narysowaniu boxa – otwiera dialog wyboru/dodania klasy.
        """
        # Dialog potrzebuje listy klas – jeśli pusta, pozwalamy tylko na nową
        classes = self.classes if self.classes else []
        dlg = ClassSelectDialog(classes, self)
        if dlg.exec_() != QDialog.Accepted:
            return

        class_id, new_name = dlg.get_result()
        if class_id is None and new_name is None:
            return

        if new_name:
            # dodanie nowej klasy w loaderze → zapis do classes.txt
            class_id = self.loader.add_class(new_name)
            self.classes = self.loader.classes
            self.viewer.set_classes(self.classes) 

        # zapis boxa w pamięci
        box = [float(class_id), cx, cy, w, h]
        self.loader.boxes[self.img_path].append(box)
        self.viewer.set_boxes(self.loader.boxes[self.img_path])
        self.refresh_list()

    def delete_box(self):
        idx = self.listBoxes.currentRow()
        if idx < 0:
            return
        del self.loader.boxes[self.img_path][idx]
        self.viewer.set_boxes(self.loader.boxes[self.img_path])
        self.refresh_list()

    def undo(self):
        self.editor.undo(self.img_path)
        self.viewer.set_boxes(self.loader.boxes[self.img_path])
        self.refresh_list()

    def accept(self):
        self.editor.accept(self.img_path)
        self.annotationsSaved.emit(self.img_path)
        QMessageBox.information(self, "Zapisano", "Anotacje zapisane do pliku YOLO.")

    def on_list_selection_changed(self, row):
        if row < 0:
            self.viewer.clear_selection()
            return
        self.viewer.select_box(row)

    def select_box_from_viewer(self, index):
        if 0 <= index < self.listBoxes.count():
            self.listBoxes.setCurrentRow(index)
