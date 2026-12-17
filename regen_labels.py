"""用更强的 yolov8m 重新生成 dataset 标签（8 类 YOLO 格式），作为更高质量的 GT"""
import glob
from pathlib import Path
from PIL import Image
from ultralytics import YOLO

ROOT = Path(__file__).parent
DATASET = ROOT / "dataset"
COCO_TO_KITTI = {
    "car": 0, "person": 1, "bus": 2, "bicycle": 3, "motorcycle": 3,
    "truck": 4, "traffic light": 5, "stop sign": 5, "train": 6,
}

model = YOLO(str(ROOT / "yolov8m.pt"))
CONF = 0.25

total_boxes = 0
for split in ["train", "val"]:
    imgs = sorted(glob.glob(str(DATASET / "images" / split / "*.jpg")))
    n_boxes = 0
    for img_path in imgs:
        img = Image.open(img_path).convert("RGB")
        r = model.predict(img, conf=CONF, verbose=False)[0]
        h, w = r.orig_shape
        lines = []
        for box in r.boxes:
            coco = model.names[int(box.cls[0])]
            kid = COCO_TO_KITTI.get(coco)
            if kid is None:
                continue
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            xc = (x1 + x2) / 2 / w
            yc = (y1 + y2) / 2 / h
            bw = (x2 - x1) / w
            bh = (y2 - y1) / h
            # 过滤行车记录仪引擎盖误检
            if bw > 0.85 and yc > 0.65:
                continue
            lines.append(f"{kid} {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}")
        label_path = Path(img_path).parent.parent.parent / "labels" / split / (Path(img_path).stem + ".txt")
        with open(label_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + ("\n" if lines else ""))
        n_boxes += len(lines)
    total_boxes += n_boxes
    print(f"{split}: {len(imgs)} images, {n_boxes} boxes")

print("total boxes:", total_boxes)
