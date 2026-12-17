# 数据预处理脚本说明

对应课件《第7章_面向无人驾驶的目标检测》第 4 章「数据预处理」（第 30-43 页）。

## 执行顺序

```
kitti_raw/
├── image_2/     ← 你需要把 KITTI 道路图像放这里
└── label_2/     ← 你需要把 KITTI 标签放这里
        │
        ├─ step1_count_categories.py   只读统计，诊断类别分布
        │
        ├─ step2_clean_labels.py       过滤 DontCare → kitti_clean/label_2/
        │
        ├─ step3_convert_to_yolo.py    格式转换 → datasets/kitti/labels/all/
        │
        ├─ step4_split_dataset.py      划分 train/val + 生成 data.yaml
        │
        └─ step5_validate_dataset.py   训练前校验（纯只读）
```

按序号依次执行：

```bash
cd D:\pythonproject
.venv\Scripts\python.exe scripts\step1_count_categories.py
.venv\Scripts\python.exe scripts\step2_clean_labels.py
.venv\Scripts\python.exe scripts\step3_convert_to_yolo.py
.venv\Scripts\python.exe scripts\step4_split_dataset.py
.venv\Scripts\python.exe scripts\step5_validate_dataset.py
```

## 运行前必须做的事

**下载 KITTI 数据集**，把以下内容放入对应目录：

| 内容 | 目标路径 | 说明 |
|------|----------|------|
| `image_2/*.png` | `D:\pythonproject\kitti_raw\image_2\` | KITTI Tracking 或 Object 数据集的道路图像 |
| `label_2/*.txt` | `D:\pythonproject\kitti_raw\label_2\` | 与图像同名的标签文件 |

> 图像与标签必须**同名配对**（`000000.png` ↔ `000000.txt`），否则 step3 会跳过。

## 各脚本作用

### step1_count_categories.py（课件第 33 页）
统计所有标签的类别分布。课件原话是「先统计再清洗，避免盲目处理数据」。
**只读**，可反复执行。

### step2_clean_labels.py（课件第 34 页）
过滤 `DontCare` 标签。

与课件原代码的一处差异：课件用 `open(txt_path, 'w')` **覆盖原文件**，
本脚本改为写入 `kitti_clean/label_2/`，保留原始数据。
原因是课件也提示了「数据清洗代码一旦执行会改变原始标签文件」。
如需原地覆盖，把脚本里的 `OUT_DIR` 改成 `LABEL_DIR` 即可。

### step3_convert_to_yolo.py（课件第 36-40 页）
KITTI 像素坐标 → YOLO 归一化坐标：

```
cx = (x1 + x2) / 2 / 图像宽
cy = (y1 + y2) / 2 / 图像高
w  = (x2 - x1) / 图像宽
h  = (y2 - y1) / 图像高
```

输出格式：`class_id cx cy w h`（6 位小数）。

### step4_split_dataset.py（课件第 41-42 页）
按 80/20 划分 train/val，创建四个标准目录，生成 `data.yaml`。

默认行为与课件一致（整体随机打乱后切分）。
额外提供 `--stratified` 选项，按是否含有效目标分层抽样，
可避免验证集偶然出现全负样本：

```bash
.venv\Scripts\python.exe scripts\step4_split_dataset.py --stratified
```

### step5_validate_dataset.py（补充，不对应课件）
训练前校验目录结构、标签数值范围、class_id 合法性、yaml 一致性。
**纯只读**，全部 PASS 后再训练。

## 类别体系

`kitti_classes.py` 是类别定义的**单一数据源**，被其他所有脚本引用。
它同时保证 `dic`、`nc`、`names` 三者顺序一致（课件第 38、47 页反复强调的约束）。

修改类别时只需改这一个文件，`data.yaml` 会在 step4 自动同步。

| class_id | 类别 |
|----------|------|
| 0 | Car |
| 1 | Pedestrian |
| 2 | Van |
| 3 | Cyclist |
| 4 | Truck |
| 5 | Misc |
| 6 | Tram |
| 7 | Person_sitting |

`DontCare` 不参与训练，在 step2 过滤。

## 产出

| 产物 | 路径 |
|------|------|
| 清洗后标签 | `D:\pythonproject\kitti_clean\label_2\` |
| YOLO 格式标签 | `D:\pythonproject\datasets\kitti\labels\all\` |
| 训练数据集 | `D:\pythonproject\datasets\kitti\{images,labels}\{train,val}\` |
| 数据集配置 | `D:\pythonproject\datasets\yolov8n-kitti.yaml` |

## 训练

step5 全部 PASS 后：

```bash
yolo train model=yolov8n.pt data=D:\pythonproject\datasets\yolov8n-kitti.yaml epochs=100 imgsz=640 device=0
```

> 当前环境 torch 为 CPU 版，`device=0` 会报错。
> CPU 训练请改用 `device=cpu`，或先安装 GPU 版 torch（见环境检查报告）。

## 已知前提

- 脚本路径为**硬编码绝对路径**，集中在各脚本顶部的常量区，迁移项目时统一修改。
- 随机种子固定为 42，重复执行划分结果一致。
- step2 与 step3 之间可以人工抽查 `kitti_clean/label_2/` 的内容再决定是否继续。