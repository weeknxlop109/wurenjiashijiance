# -*- coding: utf-8 -*-
"""
步骤 4：划分训练集与验证集，并生成 data.yaml

对应课件第 41-43 页：
    第 41 页  数据集划分原理（80% train / 20% val）
    第 42 页  核心代码：复制图像和标签到标准目录
    第 43 页  本模块小结：数据预处理产出什么

课件第 42 页的实现要点：
    - 创建 train/val 下的 images 与 labels 四个标准目录
    - random.shuffle 保证样本分布更均匀
    - 图片和同名标签一起复制，标签缺失时给出 warning

课件第 43 页明确了本模块的产出：
    干净标签、YOLO 格式、train/val 目录、类别映射（dic/nc/names 保持一致）

关于划分比例的一个说明：
    课件使用 80/20。本脚本额外提供分层抽样选项 --stratified，
    按图像是否含有效目标分组后再划分，可避免验证集偶然出现全负样本。
    默认关闭以保持与课件一致。

用法：
    python scripts/step4_split_dataset.py
    python scripts/step4_split_dataset.py --stratified   # 分层抽样
"""

import argparse
import os
import random
import shutil
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kitti_classes import CLASS_NAMES, NUM_CLASSES  # noqa: E402

LABELS_ALL_DIR = r"D:\pythonproject\datasets\kitti\labels\all"
IMAGES_DIR = r"D:\pythonproject\kitti_raw\image_2"
OUT_ROOT = r"D:\pythonproject\datasets\kitti"
YAML_PATH = r"D:\pythonproject\datasets\yolov8n-kitti.yaml"

VAL_RATIO = 0.2
SEED = 42


def ensure_dirs(root):
    """生成四个标准目录：train/val 下各含 images 与 labels。"""
    for split in ("train", "val"):
        os.makedirs(os.path.join(root, "images", split), exist_ok=True)
        os.makedirs(os.path.join(root, "labels", split), exist_ok=True)


def has_valid_label(label_path):
    """判断标签文件是否含有有效目标行。"""
    if not os.path.exists(label_path):
        return False
    with open(label_path, "r") as f:
        for line in f:
            if line.strip():
                return True
    return False


def write_yaml(root):
    """生成 data.yaml。

    对应课件第 46-47 页：
        nc 必须等于类别数量
        names 顺序必须与 kitti_classes.CLASS_DICT 的编号一致
    """
    # 使用正斜杠，避免 YAML 中反斜杠被当作转义字符
    path_value = (root + "/").replace("\\", "/")

    lines = [
        "# KITTI 目标检测数据集配置（YOLOv8）",
        "# 由 scripts/step4_split_dataset.py 自动生成",
        f"path: {path_value}",
        "train: images/train",
        "val: images/val",
        "",
        f"nc: {NUM_CLASSES}",
        "names:",
    ]
    for class_id, name in enumerate(CLASS_NAMES):
        lines.append(f"  {class_id}: {name}")

    with open(YAML_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description="划分数据集并生成 data.yaml")
    parser.add_argument(
        "--stratified",
        action="store_true",
        help="启用分层抽样：按是否含有效目标分组后再划分",
    )
    args = parser.parse_args()

    if not os.path.isdir(LABELS_ALL_DIR):
        print(f"[错误] 转换结果目录不存在：{LABELS_ALL_DIR}")
        print("请先执行步骤 3。")
        return 1

    label_files = [f for f in os.listdir(LABELS_ALL_DIR) if f.endswith(".txt")]
    if not label_files:
        print(f"[警告] 没有找到标签文件：{LABELS_ALL_DIR}")
        return 1

    ensure_dirs(OUT_ROOT)

    # 收集有图像配对的样本，并统计正负样本分布
    positive = []
    negative = []
    no_image = 0

    for label_name in label_files:
        image_name = label_name.replace(".txt", ".png")
        image_path = os.path.join(IMAGES_DIR, image_name)
        if not os.path.exists(image_path):
            no_image += 1
            continue

        label_path = os.path.join(LABELS_ALL_DIR, label_name)
        bucket = positive if has_valid_label(label_path) else negative
        bucket.append((image_name, label_path, image_path))

    print(f"标签文件数：{len(label_files)}")
    print(f"含有效目标的样本：{len(positive)}")
    print(f"无有效目标的样本：{len(negative)}")
    if no_image:
        print(f"缺少对应图像的标签：{no_image}")
    print("-" * 50)

    random.seed(SEED)

    if args.stratified:
        # 分层抽样：分别在正负样本内部按比例划分，保证两侧分布稳定
        train_items = []
        val_items = []
        for bucket in (positive, negative):
            shuffled = bucket[:]
            random.shuffle(shuffled)
            cut = int(len(shuffled) * (1 - VAL_RATIO))
            train_items.extend(shuffled[:cut])
            val_items.extend(shuffled[cut:])
        print("划分方式：分层抽样（--stratified）")
    else:
        # 与课件一致：整体打乱后按比例切分
        all_items = positive + negative
        random.shuffle(all_items)
        split = int(len(all_items) * (1 - VAL_RATIO))
        train_items = all_items[:split]
        val_items = all_items[split:]
        print("划分方式：随机打乱（与课件第 42 页一致）")

    print(f"train: {len(train_items)}  验证集 val: {len(val_items)}")
    print("-" * 50)

    missing_label = 0
    for split_name, items in (("train", train_items), ("val", val_items)):
        for image_name, label_path, image_path in items:
            # 图片复制
            shutil.copy(
                image_path,
                os.path.join(OUT_ROOT, "images", split_name, image_name),
            )
            # 标签复制配对
            if os.path.exists(label_path):
                shutil.copy(
                    label_path,
                    os.path.join(OUT_ROOT, "labels", split_name, label_name),
                )
            else:
                missing_label += 1
                print(f"warning: label missing -> {label_name}")

    if missing_label:
        print(f"[警告] {missing_label} 个样本缺少标签文件")

    write_yaml(OUT_ROOT)

    # 复查统计
    # 说明：图像数与标签数在正常情况下应当相等。
    # 若不等，说明存在「有图无标签」的样本，通常是上游步骤跳过的图像，
    # YOLO 会把这类样本当作负样本处理，需要显式暴露出来。
    print()
    print("划分结果复查：")
    for split_name in ("train", "val"):
        img_dir = os.path.join(OUT_ROOT, "images", split_name)
        lbl_dir = os.path.join(OUT_ROOT, "labels", split_name)

        images = {f[:-4] for f in os.listdir(img_dir) if f.endswith(".png")}
        labels = {f[:-4] for f in os.listdir(lbl_dir) if f.endswith(".txt")}

        pos = sum(
            1 for stem in labels
            if has_valid_label(os.path.join(lbl_dir, stem + ".txt"))
        )
        neg = len(labels) - pos
        img_only = images - labels

        print(f"  {split_name}: 图像 {len(images)}  标签 {len(labels)}"
              f"  （含有效目标 {pos} / 负样本 {neg}）")
        if img_only:
            print(f"    [提示] {len(img_only)} 张图像无对应标签，将被视为负样本")

    print()
    print(f"data.yaml 已生成：{YAML_PATH}")
    print(f"  nc = {NUM_CLASSES}")
    print(f"  names = {CLASS_NAMES}")
    print()
    print("提示：类别顺序已由 kitti_classes 统一生成，与标签中的 class_id 保持一致。")

    return 0


if __name__ == "__main__":
    sys.exit(main())