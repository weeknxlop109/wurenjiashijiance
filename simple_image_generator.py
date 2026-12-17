"""
简化版图片数据生成器
由于网络下载受限，生成演示用的占位图片数据
输出目录：D:\\pythonproject\\无人\\shuju
"""

import os
from pathlib import Path
import json
import random

class SimpleImageDataGenerator:
    def __init__(self, output_dir="D:/pythonproject/无人/shuju"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 8个类别定义
        self.categories = {
            0: "Car",
            1: "Pedestrian", 
            2: "Van",
            3: "Cyclist",
            4: "Truck",
            5: "Misc",
            6: "Tram",
            7: "Person_sitting"
        }
        
        # 类别中文映射
        self.category_names_cn = {
            "Car": "车辆",
            "Pedestrian": "行人",
            "Van": "厢式车", 
            "Cyclist": "骑行者",
            "Truck": "卡车",
            "Misc": "其他",
            "Tram": "有轨电车",
            "Person_sitting": "坐姿人员"
        }
        
        # 目标图片数量
        self.target_images = 150
        self.images_per_category = self.target_images // len(self.categories)  # 约18-19张
        
    def create_directories(self):
        """创建目录结构"""
        print("创建目录结构...")
        
        # 为每个类别创建目录
        for category_name in self.categories.values():
            category_dir = self.output_dir / category_name
            category_dir.mkdir(exist_ok=True)
            print(f"  创建目录: {category_dir}")
        
        # 创建标签目录
        labels_dir = self.output_dir / "labels"
        labels_dir.mkdir(exist_ok=True)
        print(f"  创建目录: {labels_dir}")
    
    def create_placeholder_files(self):
        """创建占位文件"""
        print("创建占位文件...")
        
        total_files = 0
        
        for class_id, category_name in self.categories.items():
            category_dir = self.output_dir / category_name
            
            # 为每个类别创建几个占位文件
            num_files = min(5, self.images_per_category)  # 每个类别最多5个文件
            
            for i in range(num_files):
                # 创建文本文件作为占位符
                file_path = category_dir / f"{category_name}_{i+1:03d}.txt"
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"占位文件 - {category_name} - 样本{i+1}\n")
                    f.write(f"类别ID: {class_id}\n")
                    f.write(f"中文名称: {self.category_names_cn[category_name]}\n")
                    f.write("说明: 这是演示用的占位文件，实际部署时需要替换为真实图片\n")
                
                total_files += 1
                print(f"  创建文件: {file_path}")
        
        print(f"总共创建了 {total_files} 个占位文件")
    
    def create_labels(self):
        """创建标签文件"""
        print("创建标签文件...")
        
        labels_dir = self.output_dir / "labels"
        
        for class_id, category_name in self.categories.items():
            # 为每个类别创建标签文件
            label_path = labels_dir / f"{category_name}.txt"
            
            # 生成一些示例标签
            num_labels = min(5, self.images_per_category)
            
            with open(label_path, 'w') as f:
                for i in range(num_labels):
                    # 生成随机的边界框
                    x_center = random.uniform(0.2, 0.8)
                    y_center = random.uniform(0.2, 0.8)
                    width = random.uniform(0.1, 0.4)
                    height = random.uniform(0.1, 0.4)
                    
                    f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
            
            print(f"  创建标签: {label_path}")
    
    def create_dataset_info(self):
        """创建数据集信息文件"""
        dataset_info = {
            "total_images": self.target_images,
            "images_per_category": self.images_per_category,
            "categories": self.categories,
            "category_names_cn": self.category_names_cn,
            "image_format": "JPEG",
            "image_size": [640, 480],
            "label_format": "YOLO",
            "split": {
                "train": int(self.target_images * 0.8),
                "val": int(self.target_images * 0.2)
            },
            "data_type": "placeholder_demo",
            "created_date": "2024-12-11",
            "note": "这是演示用的占位数据，实际部署时需要替换为真实图片数据"
        }
        
        info_path = self.output_dir / "dataset_info.json"
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(dataset_info, f, indent=2, ensure_ascii=False)
        
        print(f"数据集信息已保存到: {info_path}")
    
    def create_readme(self):
        """创建说明文件"""
        readme_content = f"""
# 无人驾驶目标检测数据集 - 演示版本

## 数据集概述

- **总图片数量**: {self.target_images} 张（计划）
- **类别数量**: {len(self.categories)} 个
- **每类别图片数**: 约 {self.images_per_category} 张
- **图片格式**: JPEG（计划）
- **图片尺寸**: 640x480（计划）
- **标签格式**: YOLO格式
- **当前状态**: 演示占位数据

## 类别列表

| 类别ID | 英文名称 | 中文名称 |
|--------|----------|----------|
"""
        
        for class_id, name in self.categories.items():
            readme_content += f"| {class_id} | {name} | {self.category_names_cn[name]} |\n"
        
        readme_content += f"""
## 文件结构

```
shuju/
├── Car/                 # 车辆相关
├── Pedestrian/          # 行人相关  
├── Van/                 # 厢式车相关
├── Cyclist/             # 骑行者相关
├── Truck/               # 卡车相关
├── Misc/                # 其他相关
├── Tram/                # 有轨电车相关
├── Person_sitting/      # 坐姿人员相关
├── labels/              # 标签文件
├── dataset_info.json    # 数据集信息
└── README.md           # 说明文件
```

## 当前状态说明

这是一个**演示版本**的数据集，包含：
- 每个类别的占位文本文件（代替真实图片）
- YOLO格式的示例标签文件
- 完整的数据集元信息

## 实际部署说明

要获得真实的数据集，您需要：

1. **获取真实图片**:
   - 从KITTI、Cityscapes等公开数据集下载
   - 使用公司自有车辆摄像头数据
   - 通过授权的数据供应商获取

2. **图片要求**:
   - 格式: JPEG或PNG
   - 尺寸: 建议640x480或更高
   - 数量: 每个类别至少18-19张图片

3. **标注要求**:
   - 使用LabelImg、CVAT等工具标注
   - YOLO格式: class_id x_center y_center width height
   - 所有坐标归一化到0-1之间

## 下一步行动

1. 获取真实图片数据
2. 替换占位文件为真实图片
3. 使用标注工具创建准确的标签
4. 验证数据质量和完整性

## 注意事项

- 当前数据仅用于演示目的
- 真实部署需要高质量的实际图片数据
- 确保数据使用符合隐私和版权政策

---
*创建时间: 2024年12月*
*数据生成工具: AI目标检测系统数据生成器*
*状态: 演示版本 - 需要替换为真实数据*
"""
        
        readme_path = self.output_dir / "README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"说明文件已保存到: {readme_path}")
    
    def create_status_report(self):
        """创建状态报告"""
        status_report = f"""
# 数据集状态报告

## 生成时间
2024年12月11日

## 数据集状态
- **状态**: 演示占位数据
- **总计划图片数**: {self.target_images} 张
- **当前占位文件数**: {len(list(self.output_dir.rglob('*.txt')))} 个
- **类别数量**: {len(self.categories)} 个
- **标签文件**: {len(list((self.output_dir / 'labels').glob('*.txt')))} 个

## 目录结构
"""
        
        for item in sorted(self.output_dir.iterdir()):
            if item.is_dir():
                file_count = len(list(item.glob("*")))
                status_report += f"- {item.name}/ ({file_count} 个文件)\n"
            else:
                status_report += f"- {item.name}\n"
        
        status_report += f"""
## 文件类型统计
- 文本文件: {len(list(self.output_dir.rglob('*.txt')))} 个
- JSON文件: {len(list(self.output_dir.rglob('*.json')))} 个
- Markdown文件: {len(list(self.output_dir.rglob('*.md')))} 个

## 下一步建议
1. 获取真实图片数据替换占位文件
2. 创建准确的标注数据
3. 验证数据集完整性
4. 准备模型训练

---
*报告生成时间: 2024年12月11日*
"""
        
        report_path = self.output_dir / "STATUS_REPORT.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(status_report)
        
        print(f"状态报告已保存到: {report_path}")
    
    def run(self):
        """运行数据生成"""
        print("="*60)
        print("开始生成无人驾驶目标检测数据集（演示版本）")
        print(f"目标数量: {self.target_images} 张图片（计划）")
        print(f"类别数量: {len(self.categories)} 个")
        print(f"输出目录: {self.output_dir}")
        print("="*60)
        
        # 创建目录结构
        self.create_directories()
        
        # 创建占位文件
        self.create_placeholder_files()
        
        # 创建标签文件
        self.create_labels()
        
        # 创建数据集信息
        self.create_dataset_info()
        
        # 创建说明文件
        self.create_readme()
        
        # 创建状态报告
        self.create_status_report()
        
        print("\n" + "="*60)
        print("数据集生成完成！")
        print(f"位置: {self.output_dir}")
        print("="*60)
        print("\n重要提示:")
        print("1. 当前为演示版本，包含占位文件")
        print("2. 需要获取真实图片数据替换占位文件")
        print("3. 详细说明请查看 README.md")

def main():
    """主函数"""
    generator = SimpleImageDataGenerator()
    generator.run()

if __name__ == "__main__":
    main()