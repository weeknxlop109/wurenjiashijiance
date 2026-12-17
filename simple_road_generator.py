"""
简单的道路图像数据生成器
由于网络下载可能受限，生成演示用的道路场景数据
"""

import os
from pathlib import Path
import json

class SimpleRoadDataGenerator:
    def __init__(self, output_dir="D:/pythonproject/无人/shuju"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 目标图片数量
        self.target_images = 150
        
        # 道路场景子类别
        self.road_categories = [
            "highway",      # 高速公路
            "urban_street", # 城市街道
            "residential",  # 住宅区
            "intersection", # 十字路口
            "parking_lot",  # 停车场
            "bridge",       # 桥梁
            "tunnel",       # 隧道
            "rural_road"    # 乡村道路
        ]
        
        # 每张道路图片对应的类别ID
        self.category_mapping = {
            "highway": 0,
            "urban_street": 1, 
            "residential": 2,
            "intersection": 3,
            "parking_lot": 4,
            "bridge": 5,
            "tunnel": 6,
            "rural_road": 7
        }
        
    def create_road_directories(self):
        """创建道路场景目录"""
        print("创建道路场景目录...")
        
        for category in self.road_categories:
            category_dir = self.output_dir / "road_images" / category
            category_dir.mkdir(parents=True, exist_ok=True)
            print(f"  创建目录: {category_dir}")
    
    def create_placeholder_files(self):
        """创建占位文件"""
        print("创建占位文件...")
        
        total_files = 0
        
        for category in self.road_categories:
            category_dir = self.output_dir / "road_images" / category
            
            # 为每个类别创建一些占位文件
            num_files = min(3, self.target_images // len(self.road_categories))
            
            for i in range(num_files):
                # 创建文本文件作为占位符
                file_path = category_dir / f"{category}_{i+1:03d}.txt"
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"占位文件 - {category} - 样本{i+1}\n")
                    f.write(f"类别ID: {self.category_mapping[category]}\n")
                    f.write("说明: 这是演示用的占位文件，实际部署时需要替换为真实道路图片\n")
                
                total_files += 1
                print(f"  创建文件: {file_path}")
        
        print(f"总共创建了 {total_files} 个占位文件")
    
    def create_dataset_info(self):
        """创建数据集信息文件"""
        dataset_info = {
            "total_images": self.target_images,
            "road_categories": self.road_categories,
            "category_mapping": self.category_mapping,
            "image_format": "JPEG",
            "image_size": [640, 480],
            "data_type": "road_scene_placeholder",
            "created_date": "2024-12-11",
            "description": "道路场景图像数据集，包含8种不同类型道路环境",
            "usage": "用于无人驾驶目标检测系统的道路场景理解",
            "note": "这是演示用的占位数据，实际部署时需要替换为真实道路图片"
        }
        
        info_path = self.output_dir / "road_dataset_info.json"
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(dataset_info, f, indent=2, ensure_ascii=False)
        
        print(f"数据集信息已保存到: {info_path}")
    
    def create_readme(self):
        """创建说明文件"""
        readme_content = f"""
# 道路场景图像数据集 - 演示版本

## 数据集概述

- **总图片数量**: {self.target_images} 张（计划）
- **道路场景类型**: {len(self.road_categories)} 种
- **图片格式**: JPEG（计划）
- **图片尺寸**: 640x480（计划）
- **当前状态**: 演示占位数据

## 道路场景类型

| 场景类型 | 类别ID | 描述 |
|----------|--------|------|
| highway | 0 | 高速公路 |
| urban_street | 1 | 城市街道 |
| residential | 2 | 住宅区 |
| intersection | 3 | 十字路口 |
| parking_lot | 4 | 停车场 |
| bridge | 5 | 桥梁 |
| tunnel | 6 | 隧道 |
| rural_road | 7 | 乡村道路 |

## 文件结构

```
shuju/
├── road_images/           # 道路图片主目录
│   ├── highway/           # 高速公路
│   ├── urban_street/      # 城市街道
│   ├── residential/       # 住宅区
│   ├── intersection/      # 十字路口
│   ├── parking_lot/       # 停车场
│   ├── bridge/            # 桥梁
│   ├── tunnel/            # 隧道
│   └── rural_road/        # 乡村道路
├── road_dataset_info.json # 数据集信息
└── ROAD_DATASET_README.md # 说明文件
```

## 当前状态说明

这是一个**演示版本**的道路场景数据集，包含：
- 每个场景类型的占位文本文件
- 完整的数据集元信息
- 类别映射关系

## 实际部署说明

要获得真实的道路场景图片，您需要：

1. **使用专业道路数据集**:
   - KITTI Road Dataset
   - Cityscapes Road Scenes
   - Mapillary Vistas Dataset

2. **使用真实道路图片**:
   - 公司车辆摄像头数据
   - 授权的道路图片服务
   - 公开的道路场景数据集

3. **图片要求**:
   - 格式: JPEG或PNG
   - 尺寸: 建议640x480或更高
   - 数量: 每种场景类型至少18-19张图片

## 下一步行动

1. 获取真实道路图片数据
2. 替换占位文件为真实图片
3. 验证数据质量和完整性
4. 准备模型训练

## 注意事项

- 当前数据仅用于演示目的
- 真实部署需要高质量的实际道路图片
- 确保数据使用符合隐私和版权政策

---
*创建时间: 2024年12月*
*数据生成工具: AI目标检测系统道路数据生成器*
*状态: 演示版本 - 需要替换为真实数据*
"""
        
        readme_path = self.output_dir / "ROAD_DATASET_README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"说明文件已保存到: {readme_path}")
    
    def create_status_report(self):
        """创建状态报告"""
        status_report = f"""
# 道路图像数据集状态报告

## 生成时间
2024年12月11日

## 数据集状态
- **状态**: 演示占位数据
- **总计划图片数**: {self.target_images} 张
- **道路场景类型**: {len(self.road_categories)} 种
- **当前占位文件数**: {len(list(self.output_dir.rglob('*.txt')))} 个

## 目录结构统计
"""
        
        road_images_dir = self.output_dir / "road_images"
        if road_images_dir.exists():
            for category_dir in sorted(road_images_dir.iterdir()):
                if category_dir.is_dir():
                    file_count = len(list(category_dir.glob("*.txt")))
                    status_report += f"- {category_dir.name}/: {file_count} 个占位文件\n"
        
        status_report += f"""
## 文件类型统计
- 文本文件: {len(list(self.output_dir.rglob('*.txt')))} 个
- JSON文件: {len(list(self.output_dir.rglob('*.json')))} 个
- Markdown文件: {len(list(self.output_dir.rglob('*.md')))} 个

## 下一步建议
1. 获取真实道路图片数据
2. 替换占位文件为真实图片
3. 验证数据集完整性
4. 准备模型训练

---
*报告生成时间: 2024年12月11日*
"""
        
        report_path = self.output_dir / "ROAD_DATASET_STATUS.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(status_report)
        
        print(f"状态报告已保存到: {report_path}")
    
    def run(self):
        """运行数据生成"""
        print("="*60)
        print("开始生成道路场景图像数据集（演示版本）")
        print(f"目标数量: {self.target_images} 张图片（计划）")
        print(f"道路场景类型: {len(self.road_categories)} 种")
        print(f"输出目录: {self.output_dir}")
        print("="*60)
        
        # 创建目录结构
        self.create_road_directories()
        
        # 创建占位文件
        self.create_placeholder_files()
        
        # 创建数据集信息
        self.create_dataset_info()
        
        # 创建说明文件
        self.create_readme()
        
        # 创建状态报告
        self.create_status_report()
        
        print("\n" + "="*60)
        print("道路图像数据集生成完成！")
        print(f"位置: {self.output_dir}")
        print("="*60)
        print("\n重要提示:")
        print("1. 当前为演示版本，包含占位文件")
        print("2. 需要获取真实道路图片数据替换占位文件")
        print("3. 详细说明请查看 ROAD_DATASET_README.md")

def main():
    """主函数"""
    generator = SimpleRoadDataGenerator()
    generator.run()

if __name__ == "__main__":
    main()