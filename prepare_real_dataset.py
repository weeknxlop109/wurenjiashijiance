"""
整理真实道路图片数据集
- 来源: BDD100K 真实行车记录仪帧(175张, 256x256) + KITTI 原图(11张, 1242x375) + Unsplash 街景(2张)
- 用 YOLOv8 (COCO 预训练) + COCO->KITTI 类别映射生成标签
- 输出: shuju/kitti_road_images (150张) / shuju/road_images (8类) / dataset (train 120 + val 30 + YOLO标签)
"""
import os
import io
import glob
import shutil
import random
from pathlib import Path

import pandas as pd
from PIL import Image
from ultralytics import YOLO

ROOT = Path(__file__).parent
TMP = ROOT / "_tmp_dl"
SHUJU = ROOT / "shuju"
DATASET = ROOT / "dataset"

CLASS_NAMES = {0: "Car", 1: "Pedestrian", 2: "Van", 3: "Cyclist",
               4: "Truck", 5: "Misc", 6: "Tram", 7: "Person_sitting"}
COCO_TO_KITTI = {
    "car": 0, "person": 1, "bus": 2, "bicycle": 3, "motorcycle": 3,
    "truck": 4, "traffic light": 5, "stop sign": 5, "train": 6,
}
ROAD_TYPES = ["highway", "urban_street", "residential", "intersection",
              "parking_lot", "bridge", "tunnel", "rural_road"]
TOTAL = 150
TRAIN_N = 120

random.seed(42)

print("[1/5] 加载 YOLOv8 模型 ...")
model = YOLO(str(ROOT / "yolov8n.pt"))

def detect(img_path_or_bytes):
    """返回 [(kitti_id, xc, yc, w, h, conf), ...] (归一化)"""
    r = model.predict(img_path_or_bytes, conf=0.35, verbose=False)[0]
    out = []
    h, w = r.orig_shape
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
        conf = float(box.conf[0])
        # 过滤行车记录仪引擎盖误检（底部横跨大宽度的框）
        if bw > 0.85 and yc > 0.65:
            continue
        out.append((kid, round(xc, 6), round(yc, 6), round(bw, 6), round(bh, 6), round(conf, 3)))
    return out

print("[2/5] 收集候选图片并检测 ...")
candidates = []  # (PIL.Image, source_name, detections)

# (a) BDD100K 帧
for f in sorted(glob.glob(str(TMP / "bdd_frames" / "*.jpg"))):
    img = Image.open(f).convert("RGB")
    dets = detect(img)
    candidates.append((img, f"bdd_{Path(f).stem}", dets))

# (b) KITTI 原图 (来自 parquet)
kitti_parquet = TMP / "kitti_text.parquet"
if kitti_parquet.exists():
    df = pd.read_parquet(kitti_parquet)
    for i in range(len(df)):
        img = Image.open(io.BytesIO(df.iloc[i]["image"]["bytes"])).convert("RGB")
        dets = detect(img)
        candidates.append((img, f"kitti_{i:03d}", dets))

# (c) 现有 Unsplash 街景 2 张
for f in sorted(glob.glob(str(SHUJU / "kitti_road_images" / "kitti_road_00*.jpg")))[:1] + \
         sorted(glob.glob(str(SHUJU / "kitti_road_images" / "kitti_road_05*.jpg")))[:1]:
    img = Image.open(f).convert("RGB")
    dets = detect(img)
    candidates.append((img, f"unsplash_{Path(f).stem}", dets))

print(f"  候选总数: {len(candidates)}")

# 优先选择有检测目标的图片
with_obj = [c for c in candidates if c[2]]
no_obj = [c for c in candidates if not c[2]]
print(f"  有目标: {len(with_obj)}  无目标: {len(no_obj)}")

# 优先保留 KITTI 原图和 Unsplash 图
priority = [c for c in with_obj if c[1].startswith(("kitti_", "unsplash_"))]
others = [c for c in with_obj if not c[1].startswith(("kitti_", "unsplash_"))]
# 按检测目标数量降序挑选
others.sort(key=lambda c: -len(c[2]))
selected = priority + others
if len(selected) < TOTAL:
    selected += no_obj
selected = selected[:TOTAL]
print(f"  最终选中: {len(selected)} 张 (其中含目标 {sum(1 for c in selected if c[2])} 张)")

print("[3/5] 写入 shuju/kitti_road_images ...")
kitti_dir = SHUJU / "kitti_road_images"
kitti_dir.mkdir(parents=True, exist_ok=True)
for old in kitti_dir.glob("*.jpg"):
    old.unlink()
for old in kitti_dir.glob("*.png"):
    old.unlink()
for idx, (img, src, dets) in enumerate(selected, 1):
    img.save(kitti_dir / f"kitti_road_{idx:03d}.jpg", "JPEG", quality=95)

print("[4/5] 写入 shuju/road_images 8 类目录 ...")
for t in ROAD_TYPES:
    d = SHUJU / "road_images" / t
    d.mkdir(parents=True, exist_ok=True)
    for old in list(d.glob("*.jpg")) + list(d.glob("*.txt")):
        old.unlink()
for i, (img, src, dets) in enumerate(selected[:80]):
    t = ROAD_TYPES[i % len(ROAD_TYPES)]
    n = i // len(ROAD_TYPES) + 1
    img.save(SHUJU / "road_images" / t / f"{t}_{n:03d}.jpg", "JPEG", quality=95)

print("[5/5] 写入 dataset (train/val + YOLO 标签) ...")
for split in ["train", "val"]:
    for sub in ["images", "labels"]:
        d = DATASET / sub / split
        d.mkdir(parents=True, exist_ok=True)
        for old in list(d.glob("*.jpg")) + list(d.glob("*.png")) + list(d.glob("*.txt")):
            old.unlink()

# 打乱顺序，前 120 训练，后 30 验证
random.shuffle(selected)
for i, (img, src, dets) in enumerate(selected):
    split = "train" if i < TRAIN_N else "val"
    stem = f"{split}_{i+1:04d}"
    img.save(DATASET / "images" / split / f"{stem}.jpg", "JPEG", quality=95)
    with open(DATASET / "labels" / split / f"{stem}.txt", "w", encoding="utf-8") as fh:
        for kid, xc, yc, bw, bh, conf in dets:
            fh.write(f"{kid} {xc} {yc} {bw} {bh}\n")

# 统计
import collections
cnt = collections.Counter()
for _, _, dets in selected:
    for kid, *_ in dets:
        cnt[CLASS_NAMES[kid]] += 1
print("\n类别分布(检测标签):", dict(cnt))
print(f"shuju/kitti_road_images: {len(list(kitti_dir.glob('*.jpg')))} 张")
print(f"dataset/images/train: {len(list((DATASET/'images'/'train').glob('*.jpg')))} 张")
print(f"dataset/images/val:   {len(list((DATASET/'images'/'val').glob('*.jpg')))} 张")
print(f"dataset/labels/train: {len(list((DATASET/'labels'/'train').glob('*.txt')))} 个")
print(f"dataset/labels/val:   {len(list((DATASET/'labels'/'val').glob('*.txt')))} 个")
print("DONE")
