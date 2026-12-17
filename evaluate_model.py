"""
在 KITTI 8 类验证集上评估模型：mAP@0.5 / Precision / Recall / F1
用法: python evaluate_model.py [model_path] [--conf 0.35] [--iou 0.5]
支持 COCO 预训练模型（自动映射到 8 类）和 8 类微调模型
"""
import os
import sys
import glob
import json
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from ultralytics import YOLO

ROOT = Path(__file__).parent
DATASET = ROOT / "dataset"

CLASS_NAMES = {0: "Car", 1: "Pedestrian", 2: "Van", 3: "Cyclist",
               4: "Truck", 5: "Misc", 6: "Tram", 7: "Person_sitting"}
COCO_TO_KITTI = {
    "car": 0, "person": 1, "bus": 2, "bicycle": 3, "motorcycle": 3,
    "truck": 4, "traffic light": 5, "stop sign": 5, "train": 6,
}


def load_gt(label_path, w, h):
    boxes = []
    if os.path.exists(label_path):
        with open(label_path, encoding="utf-8") as fh:
            for line in fh:
                p = line.strip().split()
                if len(p) < 5:
                    continue
                c = int(p[0])
                xc, yc, bw, bh = map(float, p[1:5])
                boxes.append((c, (xc - bw / 2) * w, (yc - bh / 2) * h,
                              (xc + bw / 2) * w, (yc + bh / 2) * h))
    return boxes


def predict(model, img, conf):
    r = model.predict(img, conf=conf, verbose=False)[0]
    h, w = r.orig_shape
    out = []
    for b in r.boxes:
        coco = model.names[int(b.cls[0])]
        if len(model.names) == 8:
            kid = int(b.cls[0])  # 微调后的 8 类模型，直接使用
        else:
            kid = COCO_TO_KITTI.get(coco)
        if kid is None:
            continue
        x1, y1, x2, y2 = b.xyxy[0].tolist()
        out.append((kid, x1, y1, x2, y2, float(b.conf[0])))
    return out


def iou(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    ua = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / ua if ua > 0 else 0.0


def evaluate(model_path, conf=0.35, iou_thr=0.5, split="val"):
    model = YOLO(model_path)
    img_paths = sorted(glob.glob(str(DATASET / "images" / split / "*.jpg")))

    tp = {c: 0 for c in CLASS_NAMES}
    fp = {c: 0 for c in CLASS_NAMES}
    fn = {c: 0 for c in CLASS_NAMES}
    records = {c: [] for c in CLASS_NAMES}  # (conf, is_tp)

    for img_path in img_paths:
        img = Image.open(img_path).convert("RGB")
        w, h = img.size
        label_path = img_path.replace("images", "labels").replace(".jpg", ".txt")
        gt = load_gt(label_path, w, h)
        preds = predict(model, img, conf)

        for c in CLASS_NAMES:
            g = [b[1:] for b in gt if b[0] == c]
            p = sorted([(b[1:5], b[5]) for b in preds if b[0] == c], key=lambda x: -x[1])
            matched = [False] * len(g)
            for box, conf_v in p:
                best_iou, best_j = 0.0, -1
                for j, gb in enumerate(g):
                    if matched[j]:
                        continue
                    v = iou(box, gb)
                    if v > best_iou:
                        best_iou, best_j = v, j
                if best_iou >= iou_thr and best_j >= 0:
                    matched[best_j] = True
                    tp[c] += 1
                    records[c].append((conf_v, 1))
                else:
                    fp[c] += 1
                    records[c].append((conf_v, 0))
            fn[c] += sum(1 for m in matched if not m)

    aps = []
    per_class = {}
    total_tp = sum(tp.values())
    total_fp = sum(fp.values())
    total_fn = sum(fn.values())

    for c, name in CLASS_NAMES.items():
        npos = tp[c] + fn[c]
        ap = 0.0
        if npos > 0:
            data = sorted(records[c], key=lambda x: -x[0])
            t = f = 0
            precs, recs = [], []
            for _, is_tp in data:
                if is_tp:
                    t += 1
                else:
                    f += 1
                precs.append(t / (t + f))
                recs.append(t / npos)
            mrec = [0.0] + recs + [1.0]
            mpre = [0.0] + precs + [0.0]
            for i in range(len(mpre) - 2, -1, -1):
                mpre[i] = max(mpre[i], mpre[i + 1])
            ap = sum((mrec[i + 1] - mrec[i]) * mpre[i + 1] for i in range(len(mrec) - 1))
            aps.append(ap)
        per_class[name] = {
            "tp": tp[c], "fp": fp[c], "fn": fn[c],
            "ap50": round(ap, 4),
        }

    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) else 0.0
    recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    mAP50 = float(np.mean(aps)) if aps else 0.0

    return {
        "model": Path(model_path).name,
        "split": split,
        "num_images": len(img_paths),
        "conf": conf,
        "iou_thr": iou_thr,
        "mAP50": round(mAP50, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "tp": total_tp, "fp": total_fp, "fn": total_fn,
        "per_class": per_class,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("model", nargs="?", default="yolov8n.pt")
    ap.add_argument("--conf", type=float, default=0.35)
    ap.add_argument("--iou", type=float, default=0.5)
    ap.add_argument("--split", default="val")
    ap.add_argument("--save", default=None)
    args = ap.parse_args()

    res = evaluate(args.model, conf=args.conf, iou_thr=args.iou, split=args.split)
    print(f"\n===== {res['model']} ({args.split}, conf={args.conf}) =====")
    print(f"mAP@0.5   : {res['mAP50']*100:.2f}%")
    print(f"Precision : {res['precision']*100:.2f}%")
    print(f"Recall    : {res['recall']*100:.2f}%")
    print(f"F1        : {res['f1']*100:.2f}%")
    print(f"TP={res['tp']} FP={res['fp']} FN={res['fn']}")
    for name, v in res["per_class"].items():
        print(f"  {name:<15} TP={v['tp']:<4} FP={v['fp']:<4} FN={v['fn']:<4} AP50={v['ap50']*100:.1f}%")
    if args.save:
        with open(args.save, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False, indent=2)
        print(f"saved -> {args.save}")
