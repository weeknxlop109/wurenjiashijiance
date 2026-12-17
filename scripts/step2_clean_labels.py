# -*- coding: utf-8 -*-
"""
步骤 2：过滤 DontCare 并写入清洗后的标签

对应课件第 34 页「核心代码：过滤 DontCare 并写回标签文件」。

课件原代码的做法是覆盖写回原文件（open(txt_path, 'w')），
课件也提示了风险："覆盖写入前要先确认备份，数据清洗代码一旦执行会改变原始标签文件。"

本脚本改为「不覆盖原始数据」：
    输入  kitti_raw/label_2/*.txt   （保持只读）
    输出  kitti_clean/label_2/*.txt （清洗结果写在这里）

这样原始 KITTI 标签始终完整保留，重复执行也不会累积副作用。
如确实需要原地覆盖，把 OUT_DIR 改成 LABEL_DIR 即可。

用法：
    python scripts/step2_clean_labels.py
"""

import glob
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kitti_classes import CLASS_DICT, IGNORE_CLASS  # noqa: E402

LABEL_DIR = r"D:\pythonproject\kitti_raw\label_2"
OUT_DIR = r"D:\pythonproject\kitti_clean\label_2"


def merge(labeldata):
    """把过滤后的字段重新拼成一行，保持原始 KITTI 格式不变。

    课件第 34 页调用了 merge(labeldata) 但未给出实现，
    此处按 KITTI 标签格式补全：空格连接，行尾加换行符。
    """
    return " ".join(labeldata) + "\n"


def clean_file(txt_path, out_path):
    """清洗单个标签文件，返回 (原始行数, 保留行数)。"""
    kept = 0
    total = 0
    new_txt = []

    with open(txt_path, "r") as f:
        for line in f.readlines():
            line = line.strip()
            if not line:
                continue
            total += 1
            labeldata = line.split(" ")

            # 判断是否 DontCare，是则跳过
            if labeldata[0] == IGNORE_CLASS:
                continue

            new_txt.append(merge(labeldata))
            kept += 1

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as w_tdf:
        for temp in new_txt:
            w_tdf.write(temp)

    return total, kept


def main():
    if not os.path.isdir(LABEL_DIR):
        print(f"[错误] 标签目录不存在：{LABEL_DIR}")
        return 1

    txt_list = glob.glob(os.path.join(LABEL_DIR, "*.txt"))
    if not txt_list:
        print(f"[警告] 没有找到标签文件：{LABEL_DIR}")
        return 1

    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"输入：{LABEL_DIR}")
    print(f"输出：{OUT_DIR}")
    print(f"待处理文件数：{len(txt_list)}")
    print("-" * 50)

    total_all = 0
    kept_all = 0
    removed_all = 0
    empty_files = 0
    unknown_counter = Counter()

    for txt_path in txt_list:
        out_path = os.path.join(OUT_DIR, os.path.basename(txt_path))
        total, kept = clean_file(txt_path, out_path)

        total_all += total
        kept_all += kept
        removed_all += total - kept
        if kept == 0:
            empty_files += 1

        # 顺带检查是否存在未定义类别，提前暴露转换阶段的问题
        with open(txt_path, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    name = line.split(" ")[0]
                    if name not in CLASS_DICT and name != IGNORE_CLASS:
                        unknown_counter[name] += 1

    print(f"清洗前标签行数：{total_all}")
    print(f"清洗后标签行数：{kept_all}")
    print(f"移除 {IGNORE_CLASS} 行数：{removed_all}")
    if total_all:
        print(f"噪声占比：{removed_all / total_all * 100:.2f}%")

    print()
    print("复查结果：")
    print(f"  - 清洗后无有效目标的文件：{empty_files} 个（内容为空，YOLO 会将其视为负样本）")
    if unknown_counter:
        print(f"  - 发现未定义类别：{dict(unknown_counter)}")
        print("    请先补充到 kitti_classes.CLASS_DICT，否则步骤 3 会报 KeyError")
    else:
        print("  - 所有保留类别均已定义，可以进入格式转换")

    return 0


if __name__ == "__main__":
    sys.exit(main())