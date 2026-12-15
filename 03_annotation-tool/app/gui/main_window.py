from PyQt5 import QtWidgets, QtCore

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setWindowTitle("Annotation App - Start")
        MainWindow.resize(420, 220)
        central = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title = QtWidgets.QLabel("Image Annotation Tool")
        font = title.font()
        font.setPointSize(16)
        font.setBold(True)
        title.setFont(font)
        title.setAlignment(QtCore.Qt.AlignCenter)

        subtitle = QtWidgets.QLabel("Wybierz format danych, który chcesz wczytać")
        subtitle.setAlignment(QtCore.Qt.AlignCenter)

        self.btnTask1 = QtWidgets.QPushButton("Zadanie 1: CSV (etykiety bez boxów)")
        self.btnTask2 = QtWidgets.QPushButton("Zadanie 2: YOLO (boxy + etykiety)")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch()
        layout.addWidget(self.btnTask1)
        layout.addWidget(self.btnTask2)
        layout.addStretch()

        central.setLayout(layout)
        MainWindow.setCentralWidget(central)
