# -*- coding: utf-8 -*-
"""
KITTI 类别体系定义（单一数据源）

对应课件第 31 页「类别体系：八类交通目标与 DontCare」
以及第 38 页「核心代码：类别映射字典 dic」。

KITTI 官方共 9 类标签，其中 DontCare 不作为有效训练目标，
过滤后剩余 8 类参与训练。

重要约定：
    CLASS_DICT 的顺序必须与 data.yaml 中的 names 顺序完全一致。
    顺序错位会导致训练标签与预测标签错位（见课件第 38 页）。
"""

# 不参与训练、需要过滤掉的标签
IGNORE_CLASS = "DontCare"

# 有效训练类别：类别名 -> class_id（顺序即编号依据）
CLASS_DICT = {
    "Car": 0,
    "Pedestrian": 1,
    "Van": 2,
    "Cyclist": 3,
    "Truck": 4,
    "Misc": 5,
    "Tram": 6,
    "Person_sitting": 7,
}

# 类别总数，与 data.yaml 中的 nc 必须一致
NUM_CLASSES = len(CLASS_DICT)

# 按 class_id 升序排列的类别名列表，用于生成 data.yaml 的 names 字段
CLASS_NAMES = [name for name, _ in sorted(CLASS_DICT.items(), key=lambda kv: kv[1])]


def validate() -> None:
    """自检：确保 CLASS_NAMES 与 CLASS_DICT 的编号关系一致。

    若 names 的第 i 项对应的 class_id 不等于 i，说明顺序被破坏，
    训练时会出现标签错位，应在此处提前发现。
    """
    for name, class_id in CLASS_DICT.items():
        if CLASS_NAMES[class_id] != name:
            raise ValueError(
                f"类别顺序校验失败：class_id={class_id} 应为 {name!r}，"
                f"实际为 {CLASS_NAMES[class_id]!r}"
            )
    if IGNORE_CLASS in CLASS_DICT:
        raise ValueError(f"{IGNORE_CLASS} 不应出现在训练类别中")


if __name__ == "__main__":
    validate()
    print(f"类别数量 nc = {NUM_CLASSES}")
    for name in CLASS_NAMES:
        print(f"  {CLASS_DICT[name]}: {name}")