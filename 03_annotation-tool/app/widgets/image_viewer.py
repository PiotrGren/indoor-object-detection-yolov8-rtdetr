from PyQt5.QtWidgets import QLabel
from PyQt5.QtGui import QPainter, QPen, QColor
from PyQt5.QtCore import Qt, pyqtSignal

class ImageViewer(QLabel):
    #boxAdded = pyqtSignal(list)     # [class_id, cx, cy, w, h]
    #boxSelected = pyqtSignal(int)   # index zaznaczonego boxa

    boxAdded = pyqtSignal(float, float, float, float)  # cx, cy, w, h (bez klasy)
    boxSelected = pyqtSignal(int) 

    def __init__(self):
        super().__init__()
        self._pix = None
        self.boxes = []       # lista [cls, cx, cy, w, h]
        self.classes = []
        self.add_mode = False
        self.current_class = 0

        self._start = None
        self._end = None

        self.selected_index = -1
        self.setMouseTracking(True)
        self.setCursor(Qt.ArrowCursor)
        self.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        
        self.class_colors = {}
        
        self.drag_mode = None       # 'move' albo None
        self.drag_start = None      # (x, y) punkt startowy
        self.orig_box = None        # kopia boxa przed ruchem
        
    def get_color_for_class(self, cls_id: int) -> QColor:
        if cls_id in self.class_colors:
            return self.class_colors[cls_id]

        # prosta paleta, powtarza się modulo długość
        base_colors = [
            (255, 99, 71),    # tomato
            (135, 206, 235),  # skyblue
            (50, 205, 50),    # limegreen
            (255, 215, 0),    # gold
            (147, 112, 219),  # mediumpurple
            (255, 105, 180),  # hotpink
            (244, 164, 96),   # sandybrown
            (70, 130, 180),   # steelblue
        ]
        r, g, b = base_colors[cls_id % len(base_colors)]
        color = QColor(r, g, b)
        self.class_colors[cls_id] = color
        return color
        
    def set_classes(self, classes):
        self.classes = classes
        self.update()

    def set_image(self, pix):
        self._pix = pix
        self.setPixmap(self._pix)
        self.update()

    def set_boxes(self, boxes):
        self.boxes = boxes
        self.update()

    def set_current_class(self, cls_id:int):
        self.current_class = cls_id

    def enable_add_mode(self):
        self.add_mode = True
        self.clear_selection()
        self.setCursor(Qt.CrossCursor)
        self.selected_index = -1
        self.update()

    def clear_selection(self):
        self.selected_index = -1
        self.update()

    def select_box(self, index):
        self.selected_index = index
        self.update()

    def mousePressEvent(self, e):
        if self.add_mode:
            # początek rysowania prostokąta
            self._start = (e.x(), e.y())
            self._end = None
        else:
            # wybór istniejącego boxa
            idx = self._hit_test(e.x(), e.y())
            if idx is not None:
                self.selected_index = idx
                self.boxSelected.emit(idx)
                # start przesuwania zaznaczonego boxa
                self.drag_mode = 'move'
                self.drag_start = (e.x(), e.y())
                self.orig_box = self.boxes[idx].copy()
                self.update()
            else:
                self.clear_selection()
                self.drag_mode = None
                self.drag_start = None
                self.orig_box = None

    def mouseMoveEvent(self, e):
        # 1) TRYB RYSOWANIA – zawsze kursor krzyżyk, bez hit-testu
        if self.add_mode:
            if self._start and self._pix is not None:
                iw = self._pix.width()
                ih = self._pix.height()

                # CLAMP: nie pozwalamy wyjechać poza obraz
                x = max(0, min(e.x(), iw - 1))
                y = max(0, min(e.y(), ih - 1))

                self._end = (x, y)
                self.update()
            # jeżeli add_mode, to nie wchodzimy w pozostałe gałęzie
            return

        # 2) PRZESUWANIE ZAZNACZONEGO BOXA
        if self.drag_mode == 'move' and self.drag_start and self.orig_box is not None:
            if not self._pix:
                return
            iw = self._pix.width()
            ih = self._pix.height()

            dx = e.x() - self.drag_start[0]
            dy = e.y() - self.drag_start[1]

            cls_id, cx, cy, w, h = self.orig_box
            new_cx = cx + dx / iw
            new_cy = cy + dy / ih

            # przycięcie, żeby box nie wypadł poza obraz
            new_cx = max(min(new_cx, 1.0 - w/2), w/2)
            new_cy = max(min(new_cy, 1.0 - h/2), h/2)

            self.boxes[self.selected_index] = [cls_id, new_cx, new_cy, w, h]
            self.update()
            return

        # 3) NORMALNY HOVER – pointer na boxach, strzałka poza
        idx = self._hit_test(e.x(), e.y())
        if idx is not None:
            self.setCursor(Qt.PointingHandCursor)
        else:
            self.setCursor(Qt.ArrowCursor)

    def mouseReleaseEvent(self, e):
        if self.add_mode and self._start and self._end:
            self._finish_box()

        self._start = None
        self._end = None
        self.drag_mode = None
        self.drag_start = None
        self.orig_box = None

    def _finish_box(self):
        x1, y1 = self._start
        x2, y2 = self._end
        if abs(x2 - x1) < 5 or abs(y2 - y1) < 5:
            return
        #iw, ih = self.width(), self.height()
        iw = self._pix.width()
        ih = self._pix.height()
        cx = (x1 + x2) / 2.0 / iw
        cy = (y1 + y2) / 2.0 / ih
        w = abs(x2 - x1) / iw
        h = abs(y2 - y1) / ih
        #new_box = [float(self.current_class), cx, cy, w, h]
        #self.boxAdded.emit(new_box)
        self.boxAdded.emit(cx, cy, w, h)   # <-- tylko geometria
        self.add_mode = False
        self.setCursor(Qt.ArrowCursor)
        self._start = None
        self._end = None
        self.update()
        self.add_mode = False
        self.setCursor(Qt.ArrowCursor)

    def _hit_test(self, x, y):
        #iw, ih = self.width(), self.height()
        if not self._pix:
            return None
        iw = self._pix.width()
        ih = self._pix.height()
        for i, box in enumerate(self.boxes):
            _, cx, cy, w, h = box
            bx = (cx - w/2) * iw
            by = (cy - h/2) * ih
            bw = w * iw
            bh = h * ih
            if bx <= x <= bx + bw and by <= y <= by + bh:
                return i
        return None

    def paintEvent(self, ev):
        super().paintEvent(ev)
        if not self._pix:
            return
        painter = QPainter(self)
        #iw, ih = self.width(), self.height()
        iw = self._pix.width()
        ih = self._pix.height()

        # Rysuj istniejące boxy
        for i, box in enumerate(self.boxes):
            _, cx, cy, w, h = box
            cls_id = int(box[0])
            x = int((cx - w/2) * iw)
            y = int((cy - h/2) * ih)
            bw = int(w * iw)
            bh = int(h * ih)
            
            base_color = self.get_color_for_class(cls_id)

            if i == self.selected_index:
                pen = QPen(base_color.lighter(130), 2, Qt.SolidLine)
            else:
                pen = QPen(base_color, 2, Qt.SolidLine)
            painter.setPen(pen)
            painter.drawRect(x, y, bw, bh)
            
            if self.classes and 0 <= cls_id < len(self.classes):
                label = self.classes[cls_id]
            else:
                label = str(cls_id)
            
            fm = painter.fontMetrics()
            text_w = fm.horizontalAdvance(label) + 6
            text_h = fm.height() + 1
            
            rect_x = x
            rect_y = y - text_h - 2
            
            if rect_y < 0:
                rect_y = y + bh + 2
                
            bg_color = base_color
            bg_color.setAlpha(220)    
            painter.fillRect(rect_x, rect_y, text_w, text_h, bg_color)
            
            painter.setPen(QColor(255, 255, 255))
            text_x = rect_x + 3
            text_y = rect_y + fm.ascent()
            painter.drawText(text_x, text_y, label)
            
            painter.setPen(pen)

        
        if self.add_mode and self._start and self._end:
            x1, y1 = self._start
            x2, y2 = self._end
            pen = QPen(QColor(120, 200, 120), 2, Qt.DashLine)
            painter.setPen(pen)
            painter.drawRect(
                int(min(x1, x2)),
                int(min(y1, y2)),
                int(abs(x2 - x1)),
                int(abs(y2 - y1)),
            )