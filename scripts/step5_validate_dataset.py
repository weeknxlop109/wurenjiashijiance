# -*- coding: utf-8 -*-
"""
步骤 5：训练前数据校验

本脚本不对应课件某一页，是我为补齐流程加入的验收环节。
理由：课件第 42 页提到「目录错了训练就会找不到数据」，
而目录、标签格式、类别编号三者只要有一处不一致，
错误往往要到训练中途才暴露，排查成本较高。

检查项：
    1. train/val 四个目录是否存在
    2. 每张图像是否有同名标签文件（或明确缺失）
    3. 标签数值是否越界（YOLO 要求 0-1）
    4. class_id 是否超出范围
    5. data.yaml 的 nc 与实际类别数是否一致

纯只读检查，不修改任何文件。

用法：
    python scripts/step5_validate_dataset.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kitti_classes import CLASS_DICT, NUM_CLASSES  # noqa: E402

ROOT = r"D:\pythonproject\datasets\kitti"
YAML_PATH = r"D:\pythonproject\datasets\yolov8n-kitti.yaml"


def check_dirs():
    """检查 1：四个标准目录是否存在。"""
    print("检查 1：目录结构")
    required = [
        os.path.join(ROOT, "images", "train"),
        os.path.join(ROOT, "images", "val"),
        os.path.join(ROOT, "labels", "train"),
        os.path.join(ROOT, "labels", "val"),
    ]
    ok = True
    for path in required:
        exists = os.path.isdir(path)
        print(f"  [{'OK' if exists else 'MISSING'}] {path}")
        ok = ok and exists
    return ok


def check_labels(split):
    """检查 2-4：标签数值范围、class_id 合法性、图像配对。"""
    print()
    print(f"检查 2-4：{split} 集标签质量")

    img_dir = os.path.join(ROOT, "images", split)
    lbl_dir = os.path.join(ROOT, "labels", split)

    if not os.path.isdir(lbl_dir):
        print(f"  [SKIP] 目录不存在：{lbl_dir}")
        return True

    label_files = [f for f in os.listdir(lbl_dir) if f.endswith(".txt")]
    if not label_files:
        print("  [WARN] 标签目录为空")
        return False

    out_of_range = 0
    bad_class_id = 0
    bad_field_count = 0
    total_lines = 0
    seen_ids = set()

    for name in label_files:
        with open(os.path.join(lbl_dir, name), "r") as f:
            for lineno, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                total_lines += 1
                parts = line.split(" ")

                # YOLO 格式应为 5 列：class_id cx cy w h
                if len(parts) != 5:
                    bad_field_count += 1
                    print(f"  [ERROR] {name}:{lineno} 字段数为 {len(parts)}，应为 5")
                    continue

                try:
                    class_id = int(parts[0])
                    coords = [float(v) for v in parts[1:]]
                except ValueError:
                    bad_field_count += 1
                    print(f"  [ERROR] {name}:{lineno} 数值解析失败：{line!r}")
                    continue

                seen_ids.add(class_id)

                if class_id not in CLASS_DICT.values():
                    bad_class_id += 1
                    print(f"  [ERROR] {name}:{lineno} class_id={class_id} 超出范围")

                # YOLO 要求归一化坐标落在 0-1
                if any(v < -0.001 or v > 1.001 for v in coords):
                    out_of_range += 1
                    print(f"  [ERROR] {name}:{lineno} 坐标越界：{coords}")

    print(f"  标签文件数：{len(label_files)}  标签行总数：{total_lines}")
    print(f"  字段数异常：{bad_field_count}")
    print(f"  class_id 越界：{bad_class_id}")
    print(f"  坐标越界：{out_of_range}")

    if seen_ids:
        print(f"  出现的 class_id：{sorted(seen_ids)}")

    return bad_field_count == 0 and bad_class_id == 0 and out_of_range == 0


def check_image_pairing(split):
    """检查 2 补充：图像与标签的配对情况。"""
    print()
    print(f"检查（补充）：{split} 集图像-标签配对")

    img_dir = os.path.join(ROOT, "images", split)
    lbl_dir = os.path.join(ROOT, "labels", split)

    if not os.path.isdir(img_dir):
        print(f"  [SKIP] 目录不存在：{img_dir}")
        return True

    images = {f.rsplit(".", 1)[0] for f in os.listdir(img_dir) if f.endswith(".png")}
    labels = {f[:-4] for f in os.listdir(lbl_dir) if f.endswith(".txt")} if os.path.isdir(lbl_dir) else set()

    img_only = images - labels
    lbl_only = labels - images

    print(f"  图像数：{len(images)}  标签数：{len(labels)}")
    print(f"  有图无标签：{len(img_only)}")
    print(f"  有标签无图：{len(lbl_only)}")

    if lbl_only:
        print(f"  [WARN] 孤立标签示例：{sorted(lbl_only)[:5]}")

    return True


def check_yaml():
    """检查 5：data.yaml 的 nc 与实际类别数是否一致。"""
    print()
    print("检查 5：data.yaml 一致性")

    if not os.path.exists(YAML_PATH):
        print(f"  [MISSING] 文件不存在：{YAML_PATH}")
        return False

    nc = None
    names = {}
    with open(YAML_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("nc:"):
                nc = int(line.split(":", 1)[1].strip())
            elif len(line) > 2 and line[0].isdigit() and ":" in line:
                key, value = line.split(":", 1)
                names[int(key)] = value.strip()

    ok = True
    if nc is None:
        print("  [ERROR] 未找到 nc 配置")
        ok = False
    elif nc != NUM_CLASSES:
        print(f"  [ERROR] nc={nc}，但类别字典有 {NUM_CLASSES} 类")
        ok = False
    else:
        print(f"  [OK] nc={nc}")

    if not names:
        print("  [ERROR] 未找到 names 配置")
        ok = False
    else:
        for class_id, name in sorted(names.items()):
            expected = [k for k, v in CLASS_DICT.items() if v == class_id]
            if not expected:
                print(f"  [ERROR] names 中 {class_id}: {name} 无对应字典项")
                ok = False
            elif expected[0] != name:
                print(f"  [ERROR] names[{class_id}]={name!r}，字典中应为 {expected[0]!r}")
                ok = False
        if ok:
            print(f"  [OK] names 与 CLASS_DICT 完全一致（{len(names)} 项）")

    return ok


def main():
    print("=" * 56)
    print("数据集聚合校验")
    print("=" * 56)

    results = []
    results.append(("目录结构", check_dirs()))

    for split in ("train", "val"):
        results.append((f"{split} 标签质量", check_labels(split)))
        results.append((f"{split} 图像配对", check_image_pairing(split)))

    results.append(("yaml 一致性", check_yaml()))

    print()
    print("=" * 56)
    print("校验汇总")
    print("=" * 56)
    all_ok = True
    for name, ok in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
        all_ok = all_ok and ok

    print()
    if all_ok:
        print("全部检查通过，可以开始训练。")
        print(f"训练命令示例：")
        print(f"  yolo train model=yolov8n.pt data={YAML_PATH} epochs=100 imgsz=640 device=0")
    else:
        print("存在未通过项，请先修复上述问题再训练。")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())