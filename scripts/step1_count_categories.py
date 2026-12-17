# -*- coding: utf-8 -*-
"""
步骤 1：读取所有标签文件并统计类别分布

对应课件第 33 页「核心代码：读取所有标签文件并统计类别」。

设计意图（课件原话）：
    "先统计再清洗，避免在不了解原始类别分布的情况下盲目处理数据。"

本脚本是只读的诊断工具，不会修改任何标签文件，可以安全地反复执行。

用法：
    python scripts/step1_count_categories.py
"""

import glob
import os
import sys
from collections import Counter

# 允许直接运行本文件时导入同目录模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kitti_classes import CLASS_DICT, IGNORE_CLASS  # noqa: E402

# KITTI 原始标签目录（label_2）
LABEL_PATH = r"D:\pythonproject\kitti_raw\label_2"


def show_category(txt_list):
    """统计所有标签文件中出现过的类别及各自数量。

    与课件第 33 页代码逻辑一致：
        glob 批量定位 -> 逐行解析取第一列 -> 统计
    区别在于此处用 Counter 记录数量而非仅用 set 去重，
    因为数量分布能直接反映数据是否严重失衡。
    """
    counter = Counter()

    for txt_path in txt_list:
        with open(txt_path, "r") as f:
            for line in f.readlines():
                line = line.strip()
                if not line:
                    continue
                # 每行标签的第一列就是类别名称
                labeldata = line.split(" ")
                counter[labeldata[0]] += 1

    return counter


def main():
    if not os.path.isdir(LABEL_PATH):
        print(f"[错误] 标签目录不存在：{LABEL_PATH}")
        print("请确认 KITTI 数据集的 label_2 目录已下载到该路径。")
        return 1

    # glob 获取 label 目录下所有 txt 标签文件
    txt_list = glob.glob(os.path.join(LABEL_PATH, "*.txt"))

    if not txt_list:
        print(f"[警告] 目录下没有任何 txt 标签文件：{LABEL_PATH}")
        return 1

    print(f"标签目录：{LABEL_PATH}")
    print(f"标签文件数：{len(txt_list)}")
    print("-" * 50)

    counter = show_category(txt_list)

    total = sum(counter.values())
    print(f"{'类别':<16}{'数量':>10}{'占比':>10}")
    print("-" * 50)

    # 先列出有效类别，再列出被过滤类别，最后是未知类别
    for name in sorted(counter, key=lambda k: -counter[k]):
        count = counter[name]
        ratio = count / total * 100
        if name == IGNORE_CLASS:
            mark = "  <- 将被过滤"
        elif name not in CLASS_DICT:
            mark = "  <- 未在 dic 中定义，需检查"
        else:
            mark = ""
        print(f"{name:<16}{count:>10}{ratio:>9.2f}%{mark}")

    print("-" * 50)
    print(f"{'总计':<16}{total:>10}")

    # 数据质量诊断
    ignored = counter.get(IGNORE_CLASS, 0)
    unknown = {k: v for k, v in counter.items() if k not in CLASS_DICT and k != IGNORE_CLASS}

    print()
    print("数据质量诊断：")
    if ignored:
        print(f"  - 含 {IGNORE_CLASS} 标签 {ignored} 条，占 {ignored / total * 100:.2f}%，将被过滤")
    else:
        print(f"  - 未发现 {IGNORE_CLASS} 标签")

    if unknown:
        print(f"  - 发现未在类别字典中定义的类别：{unknown}")
        print("    这些标签在格式转换时会触发 KeyError，需先补充到 CLASS_DICT")
    else:
        print("  - 所有类别均已在 CLASS_DICT 中定义")

    return 0


if __name__ == "__main__":
    sys.exit(main())