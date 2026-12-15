# Indoor Object Detection for Mobile Robots: YOLOv8 vs RT-DETR

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/PyTorch-EE4C2C?logo=pytorch&logoColor=white" alt="PyTorch">
  <img src="https://img.shields.io/badge/Ultralytics-YOLOv8%20%7C%20RT--DETR-111F68" alt="Ultralytics">
  <img src="https://img.shields.io/badge/TensorFlow-2.x-FF6F00?logo=tensorflow&logoColor=white" alt="TensorFlow">
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white" alt="OpenCV">
  <img src="https://img.shields.io/badge/PyQt5-41CD52?logo=qt&logoColor=white" alt="PyQt5">
  <a href="https://colab.research.google.com/github/PiotrGren/indoor-object-detection-yolov8-rtdetr/blob/main/04_yolov8-vs-rtdetr/train_and_evaluate.ipynb"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open in Colab"></a>
    <img src="https://img.shields.io/badge/License-AGPL--3.0-blue" alt="License">
</p>

An end-to-end computer vision pipeline for indoor scenes recorded by mobile robots. It covers pretrained-model inference, data labeling, a custom annotation tool, and the training and comparison of two modern object detectors on a held-out test set.

<table align="center">
  <tr>
    <th>YOLOv8n</th>
    <th>RT-DETR-L</th>
    <th>What differs</th>
  </tr>
  <tr>
    <td><img src="assets/pair1_yolov8n.jpg" width="260" alt="YOLOv8n, example 1"></td>
    <td><img src="assets/pair1_rtdetr-l.jpg" width="260" alt="RT-DETR-L, example 1"></td>
    <td>RT-DETR-L is more confident on the door (0.89 vs 0.75) and the extinguisher (0.87 vs 0.81). YOLOv8n adds a low-confidence window (0.30).</td>
  </tr>
  <tr>
    <td><img src="assets/pair2_yolov8n.jpg" width="260" alt="YOLOv8n, example 2"></td>
    <td><img src="assets/pair2_rtdetr-l.jpg" width="260" alt="RT-DETR-L, example 2"></td>
    <td>YOLOv8n returns two window boxes. RT-DETR-L returns one, with higher confidence (0.78).</td>
  </tr>
  <tr>
    <td><img src="assets/pair3_yolov8n.jpg" width="260" alt="YOLOv8n, example 3"></td>
    <td><img src="assets/pair3_rtdetr-l.jpg" width="260" alt="RT-DETR-L, example 3"></td>
    <td>YOLOv8n misses the whiteboard. RT-DETR-L detects it (0.91).</td>
  </tr>
</table>

## Highlights

- **Two detectors trained and compared** with Ultralytics, using transfer learning from COCO: YOLOv8n and RT-DETR-L, for 5 classes (door, whiteboard, window, fire extinguisher, hydrant).
- **A held-out test set of 4,000 images** from two rooms and two cameras. I labeled and verified it myself, and it was never used in training.
- **RT-DETR-L reaches mAP50 0.841 and YOLOv8n 0.794**, but YOLOv8n is **5× faster**: 3.2 ms vs 16.0 ms per image on an NVIDIA L4.
- **A custom annotation tool** (PyQt5 + OpenCV) for reviewing detections and editing YOLO bounding boxes.

## Results (held-out test set, 4,000 images)

| Model | mAP50 | mAP50-95 | Precision | Recall | Inference / image | Training (30 epochs) |
|---|---|---|---|---|---|---|
| YOLOv8n | 0.794 | 0.626 | 0.823 | 0.765 | **3.2 ms** | **~50 min** |
| RT-DETR-L | **0.841** | **0.654** | **0.846** | **0.838** | 16.0 ms | ~6 h |

mAP50 per class:

| Class | YOLOv8n | RT-DETR-L |
|---|---|---|
| door | 0.847 | 0.912 |
| whiteboard | 0.830 | 0.844 |
| window | 0.587 | 0.666 |
| fire extinguisher | 0.913 | 0.940 |

Hydrants appear only in the corridor sequences, so the test rooms contain none.

**Takeaways**

- **Speed vs accuracy:** RT-DETR-L is more accurate, especially on the hard classes (window, door), and makes fewer false positives on light reflections. YOLOv8n is the practical choice for a robot with limited compute.
- **Domain shift:** YOLOv8n reaches mAP50 0.988 on the internal validation split but 0.794 in the unseen rooms. New lighting and cameras cost more than any extra training would recover.
- **Label quality:** windows are the weakest class, largely because annotators framed partly covered or distant windows differently.

## Pipeline

| Step | Folder | What it does |
|---|---|---|
| 1 | [`01_yolov3-scene-metadata`](01_yolov3-scene-metadata) | Runs a pretrained YOLOv3 (COCO, TensorFlow 2) over robot camera sequences and writes per-image object-presence metadata (14 classes) to CSV. |
| 2 | [`02_dataset-labeling`](02_dataset-labeling) | Labels 5 new classes in my assigned sequences: Roboflow auto-labeling, then manual review and correction of every image. Includes scripts that remap class IDs and restore the original file names after export. |
| 3 | [`03_annotation-tool`](03_annotation-tool) | A desktop app (PyQt5 + OpenCV). It shows the step-1 CSV results in a gallery, and lets you view, draw, move, delete and relabel YOLO boxes, create new classes, undo changes, and save YOLO `.txt` files. |
| 4 | [`04_yolov8-vs-rtdetr`](04_yolov8-vs-rtdetr) | Trains YOLOv8n and RT-DETR-L (Google Colab, NVIDIA L4) and evaluates both on the held-out test set. Training curves, PR/F1 curves and confusion matrices are in `results/`. |

<p align="center">
  <img src="03_annotation-tool/screenshots/gallery.png" width="70%" alt="Annotation tool: gallery view">
</p>

## Data

- **Images:** MDDRobots, *Multi-Domain Dataset for Robots* (P. Woźniak, T. Krzeszowski, B. Kwolek, 2025), [Zenodo](https://doi.org/10.5281/zenodo.15340287), CC BY 4.0. The images are not included in this repository.
- **Training data:** 15,840 training and 1,760 validation images (random 90/10 split). The labels were pooled from the whole course group.
- **Test data:** 4,000 images from room F105 (RobotPiCamera) and room F107 (XTION), labeled and verified by me.
- **Label format:** YOLO (`class x_center y_center width height`, normalised). Classes: `0 door`, `1 whiteboard`, `2 window`, `3 extinguisher`, `4 hydrant`.

## Quick start

### Annotation tool (local)

```bash
cd 03_annotation-tool
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cd app
python main.py
```

Choose a mode and point the app to a dataset folder. The expected folder layouts are described in [`README_PL.md`](03_annotation-tool/README_PL.md).

### Training and evaluation (Google Colab)

1. Put `train_data.zip` and `test_data.zip` (YOLO layout: `images/` + `labels/`) in the root of your Google Drive.
2. Open the notebook with the **Open in Colab** badge, select a GPU runtime and run all cells.
3. All results are packed into one zip at the end.

### Trained weights

Download `yolov8n_best.pt` and `rtdetr-l_best.pt` from [Releases](../../releases), then:

```python
from ultralytics import YOLO, RTDETR

model = YOLO("yolov8n_best.pt")   # or: RTDETR("rtdetr-l_best.pt")
model.predict("path/to/images", conf=0.25, save=True)
```

### YOLOv3 metadata notebook

This notebook needs the YOLOv3 TensorFlow 2 implementation from DataHacker.rs ([original notebook](https://colab.research.google.com/github/maticvl/dataHacker/blob/master/CNN/DataHacker_rs_%20YoloV3%20TF2.0.ipynb)). Save it as `01_yolov3-scene-metadata/content/YOLO_Script.ipynb`. It downloads `yolov3.weights` itself. The dataset goes in `data/`.

## Repository structure

```
.
├── 01_yolov3-scene-metadata/   # pretrained YOLOv3 -> per-image CSV metadata
├── 02_dataset-labeling/        # label post-processing scripts
├── 03_annotation-tool/         # PyQt5 app: app/, screenshots/, README_PL.md
├── 04_yolov8-vs-rtdetr/        # Colab training/evaluation notebook + results/
├── assets/                     # images used in this README
└── docs/                       # detailed reports (Polish)
```

## Tech stack

Python 3.12 · PyTorch · Ultralytics (YOLOv8, RT-DETR) · TensorFlow 2 · OpenCV · NumPy · PyQt5 · Roboflow · Google Colab (NVIDIA L4)

## Documentation

Detailed reports, in Polish: [labeling](docs/02_labeling_report_PL.pdf), [detection experiments](docs/04_detection_report_PL.pdf), and the [annotation tool manual](03_annotation-tool/README_PL.md).

## Context

Course project for *Machine Learning in Python*, part of the M.Sc. in Computer Science (Intelligent Systems Engineering) at Rzeszów University of Technology, 2025/26. Individual work; the training labels were shared within the course group.

## License

Code and trained weights: AGPL-3.0, because the project uses Ultralytics, whose code and trained models are licensed under AGPL-3.0. Dataset: MDDRobots, CC BY 4.0. Please cite the original authors.
