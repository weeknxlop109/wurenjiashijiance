# -*- coding: utf-8 -*-
"""
步骤 3：KITTI 标签格式转换为 YOLO 格式

对应课件第 36-40 页：
    第 36 页  标注格式转换原理（KITTI 坐标 -> YOLO 坐标）
    第 37 页  YOLO 标签格式说明
    第 39 页  核心代码：遍历图像并找到对应标签
    第 40 页  核心代码：边界框归一化与写入新标签

坐标转换公式（课件第 36 页）：
    cx = (x1 + x2) / 2 / 图像宽
    cy = (y1 + y2) / 2 / 图像高
    w  = (x2 - x1) / 图像宽
    h  = (y2 - y1) / 图像高

KITTI 标签行格式（空格分隔，共 15 列）：
    [0]类型 [1]截断 [2]遮挡 [3]算法 [4]x1 [5]y1 [6]x2 [7]y2
    [8]高 [9]宽 [10]长 [11]位置x [12]位置y [13]位置z [14]旋转角

YOLO 标签行格式：
    class_id x_center y_center width height
    （四个数值均为归一化到 0-1 的比例，保留 6 位小数）

用法：
    python scripts/step3_convert_to_yolo.py
"""

import glob
import os
import sys
from collections import Counter

import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kitti_classes import CLASS_DICT, IGNORE_CLASS  # noqa: E402

IMAGE_DIR = r"D:\pythonproject\kitti_raw\image_2"
LABEL_DIR = r"D:\pythonproject\kitti_clean\label_2"   # 步骤 2 的输出
OUT_DIR = r"D:\pythonproject\datasets\kitti\labels\all"


def changeformat(img_list, label_dir, out_dir):
    """遍历图像，读取对应标签并转换为 YOLO 格式写入。

    课件第 39 页的关键实现：
        1. 从图像名替换扩展名得到同名标签文件
        2. 标签不存在则跳过（continue）
        3. 用 cv2.imread 读取图像以获取真实宽高 h, w
        4. 用宽高倒数 dw = 1.0/w, dh = 1.0/h 做归一化
    """
    os.makedirs(out_dir, exist_ok=True)

    converted = 0
    skipped_no_label = 0
    skipped_no_image = 0
    skipped_no_box = 0
    bad_lines = Counter()
    class_counter = Counter()

    for img_name in img_list:
        image_name = os.path.basename(img_name)
        label_file = os.path.join(
            label_dir,
            image_name.replace(".png", ".txt"),
        )

        # 检查标签文件是否真实存在
        if not os.path.exists(label_file):
            skipped_no_label += 1
            continue

        # 读取图像宽高用于坐标归一化
        img = cv2.imread(img_name)
        if img is None:
            skipped_no_image += 1
            continue
        h, w, _ = img.shape

        # 输出文件与图像同名，扩展名改为 .txt
        out_file_path = os.path.join(out_dir, image_name.replace(".png", ".txt"))

        with open(label_file, "r") as f:
            lines = f.readlines()

        with open(out_file_path, "w") as out_file:
            for line in lines:
                line = line.strip()
                if not line:
                    continue

                label = line.split(" ")
                category = label[0]

                # 双保险：即使步骤 2 未执行，此处也会过滤
                if category == IGNORE_CLASS:
                    continue

                if category not in CLASS_DICT:
                    bad_lines[category] += 1
                    continue

                # KITTI 使用 x1,y1,x2,y2 像素绝对坐标
                try:
                    x1 = float(label[4])
                    y1 = float(label[5])
                    x2 = float(label[6])
                    y2 = float(label[7])
                except (IndexError, ValueError):
                    bad_lines[f"{category}(字段不足)"] += 1
                    continue

                dw = 1.0 / w
                dh = 1.0 / h

                # 归一化中心点与宽高
                bx = (x1 + x2) / 2.0 * dw
                by = (y1 + y2) / 2.0 * dh
                bw = (x2 - x1) * dw
                bh = (y2 - y1) * dh

                # 裁剪到 0-1 范围，避免边界框越界
                bx = min(max(bx, 0.0), 1.0)
                by = min(max(by, 0.0), 1.0)
                bw = min(max(bw, 0.0), 1.0)
                bh = min(max(bh, 0.0), 1.0)

                # 过滤零面积框，这类框对训练无益且可能引起异常
                if bw <= 0 or bh <= 0:
                    skipped_no_box += 1
                    continue

                new_line = (
                    f"{CLASS_DICT[category]} "
                    f"{bx:.6f} {by:.6f} {bw:.6f} {bh:.6f}\n"
                )
                out_file.write(new_line)
                class_counter[category] += 1
                converted += 1

    stats = {
        "converted": converted,
        "skipped_no_label": skipped_no_label,
        "skipped_no_image": skipped_no_image,
        "skipped_no_box": skipped_no_box,
        "bad_lines": bad_lines,
        "class_counter": class_counter,
    }
    return stats


def main():
    for name, path in (("图像目录", IMAGE_DIR), ("标签目录", LABEL_DIR)):
        if not os.path.isdir(path):
            print(f"[错误] {name}不存在：{path}")
            print("请先执行步骤 1、2，或确认 KITTI 数据已下载。")
            return 1

    img_list = glob.glob(os.path.join(IMAGE_DIR, "*.png"))
    if not img_list:
        print(f"[警告] 没有找到 png 图像：{IMAGE_DIR}")
        return 1

    print(f"图像目录：{IMAGE_DIR}")
    print(f"标签目录：{LABEL_DIR}")
    print(f"输出目录：{OUT_DIR}")
    print(f"图像数量：{len(img_list)}")
    print("-" * 50)

    stats = changeformat(img_list, LABEL_DIR, OUT_DIR)

    print(f"成功转换标签行数：{stats['converted']}")
    print(f"跳过（无对应标签文件）：{stats['skipped_no_label']}")
    print(f"跳过（图像无法读取）：{stats['skipped_no_image']}")
    print(f"跳过（零面积框）：{stats['skipped_no_box']}")
    print("-" * 50)

    print("各类别标签数量：")
    if stats["class_counter"]:
        for name, count in sorted(stats["class_counter"].items(),
                                  key=lambda kv: CLASS_DICT[kv[0]]):
            print(f"  {CLASS_DICT[name]}: {name:<16}{count}")
    else:
        print("  （无数据）")

    if stats["bad_lines"]:
        print()
        print(f"[注意] 无法识别的标签行：{dict(stats['bad_lines'])}")
        print("       请补充到 kitti_classes.CLASS_DICT 后重新运行")

    return 0


if __name__ == "__main__":
    sys.exit(main())