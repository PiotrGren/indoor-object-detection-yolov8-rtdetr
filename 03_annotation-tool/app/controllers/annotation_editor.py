from copy import deepcopy
from pathlib import Path

class AnnotationEditor:
    def __init__(self, loader):
        self.loader = loader
        self.undo_state = {}

    def start_edit(self, img_path):
        # zapamiętaj stan tylko dla danego obrazu
        self.undo_state[img_path] = deepcopy(self.loader.boxes[img_path])

    def undo(self, img_path):
        if img_path in self.undo_state:
            self.loader.boxes[img_path] = deepcopy(self.undo_state[img_path])

    def accept(self, img_path):
        # zapis do YOLO TXT
        self.loader.labels_dir.mkdir(parents=True, exist_ok=True)
        txt = self.loader.labels_dir / (Path(img_path).stem + ".txt")
        with open(txt, "w", encoding="utf-8") as f:
            for box in self.loader.boxes[img_path]:
                f.write(" ".join(map(str, box)) + "\n")
