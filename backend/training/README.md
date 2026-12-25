# YOLO11 Logo Detector — Fine-Tuning

Dataset: `gabvero/logo-detections` v2 (Roboflow)
- 27 brand logo classes (adidas, apple, bmw, ..., yahoo)
- Train: 523 images | Val: 149 images | Test: 75 images

## Training
Base model: `yolo11n.pt` (COCO pretrained)
- Epochs: 50, imgsz: 640, batch: 16, device: T4 GPU (free Colab)

## Results — Full Fine-Tuning vs LoRA

| Method | mAP@0.5 | mAP@0.5:0.95 | Precision | Recall | Inference |
|---|---|---|---|---|---|
| Full fine-tune (YOLO11n, 50 ep) | **0.667** | **0.502** | **0.687** | **0.612** | **4.0 ms** |
| LoRA (YOLO-Master, r=16) | 0.549 | 0.403 | 0.568 | 0.501 | 9.4 ms |

## Artifacts
- `colab_finetune_yolo11_logo_detector.ipynb` — Colab notebook
- `../models/logo_detector.pt` — fine-tuned weights (full fine-tune)
- `docs/screenshots/training_results_full.png` — mAP/loss curves
- `docs/screenshots/val_batch0_pred_full.jpg` — sample predictions
