"""
使用Python标准库从网络下载图片
由于requests库不可用，使用urllib.request
"""

import urllib.request
import urllib.parse
import json
import os
from pathlib import Path
import time
import random

class SimpleImageDownloader:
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
        
    def download_image_from_url(self, url, save_path):
        """从URL下载图片"""
        try:
            # 设置User-Agent避免被拒绝
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            req = urllib.request.Request(url, headers=headers)
            response = urllib.request.urlopen(req, timeout=10)
            
            if response.getcode() == 200:
                with open(save_path, 'wb') as f:
                    f.write(response.read())
                return True
            else:
                return False
                
        except Exception as e:
            print(f"    下载失败: {e}")
            return False
    
    def create_category_directories(self):
        """创建类别目录"""
        print("创建类别目录...")
        
        for category_name in self.categories.values():
            category_dir = self.output_dir / category_name
            category_dir.mkdir(exist_ok=True)
            print(f"  创建目录: {category_dir}")
    
    def download_sample_images(self):
        """下载示例图片"""
        print("开始下载示例图片...")
        
        # 使用一些公开的免费图片源
        # 这里使用Placeholder图片服务作为示例
        placeholder_urls = {
            "Car": [
                "https://via.placeholder.com/640x480/3B82F6/FFFFFF?text=Car+Sample+1",
                "https://via.placeholder.com/640x480/3B82F6/FFFFFF?text=Car+Sample+2",
                "https://via.placeholder.com/640x480/3B82F6/FFFFFF?text=Car+Sample+3"
            ],
            "Pedestrian": [
                "https://via.placeholder.com/640x480/10B981/FFFFFF?text=Pedestrian+Sample+1",
                "https://via.placeholder.com/640x480/10B981/FFFFFF?text=Pedestrian+Sample+2",
                "https://via.placeholder.com/640x480/10B981/FFFFFF?text=Pedestrian+Sample+3"
            ],
            "Van": [
                "https://via.placeholder.com/640x480/F59E0B/FFFFFF?text=Van+Sample+1",
                "https://via.placeholder.com/640x480/F59E0B/FFFFFF?text=Van+Sample+2",
                "https://via.placeholder.com/640x480/F59E0B/FFFFFF?text=Van+Sample+3"
            ],
            "Cyclist": [
                "https://via.placeholder.com/640x480/EF4444/FFFFFF?text=Cyclist+Sample+1",
                "https://via.placeholder.com/640x480/EF4444/FFFFFF?text=Cyclist+Sample+2",
                "https://via.placeholder.com/640x480/EF4444/FFFFFF?text=Cyclist+Sample+3"
            ],
            "Truck": [
                "https://via.placeholder.com/640x480/9333EA/FFFFFF?text=Truck+Sample+1",
                "https://via.placeholder.com/640x480/9333EA/FFFFFF?text=Truck+Sample+2",
                "https://via.placeholder.com/640x480/9333EA/FFFFFF?text=Truck+Sample+3"
            ],
            "Misc": [
                "https://via.placeholder.com/640x480/6B7280/FFFFFF?text=Misc+Sample+1",
                "https://via.placeholder.com/640x480/6B7280/FFFFFF?text=Misc+Sample+2",
                "https://via.placeholder.com/640x480/6B7280/FFFFFF?text=Misc+Sample+3"
            ],
            "Tram": [
                "https://via.placeholder.com/640x480/EC4899/FFFFFF?text=Tram+Sample+1",
                "https://via.placeholder.com/640x480/EC4899/FFFFFF?text=Tram+Sample+2",
                "https://via.placeholder.com/640x480/EC4899/FFFFFF?text=Tram+Sample+3"
            ],
            "Person_sitting": [
                "https://via.placeholder.com/640x480/14B8A6/FFFFFF?text=Person+Sitting+Sample+1",
                "https://via.placeholder.com/640x480/14B8A6/FFFFFF?text=Person+Sitting+Sample+2",
                "https://via.placeholder.com/640x480/14B8A6/FFFFFF?text=Person+Sitting+Sample+3"
            ]
        }
        
        total_downloaded = 0
        
        for category_name, urls in placeholder_urls.items():
            print(f"\n下载 {category_name} 类别图片...")
            
            category_dir = self.output_dir / category_name
            
            for i, url in enumerate(urls):
                if i >= self.images_per_category:  # 限制每类别数量
                    break
                    
                image_path = category_dir / f"{category_name}_{i+1:03d}.jpg"
                
                print(f"  下载图片 {i+1}/{self.images_per_category}: {image_path.name}")
                
                if self.download_image_from_url(url, image_path):
                    total_downloaded += 1
                    print(f"    ✓ 下载成功")
                else:
                    print(f"    ✗ 下载失败，创建占位文件")
                    # 如果下载失败，创建占位文本文件
                    placeholder_path = category_dir / f"{category_name}_{i+1:03d}.txt"
                    with open(placeholder_path, 'w', encoding='utf-8') as f:
                        f.write(f"占位文件 - {category_name} - 样本{i+1}\n")
                        f.write(f"类别ID: {self.categories[category_name]}\n")
                        f.write(f"中文名称: {self.category_names_cn[category_name]}\n")
                
                # 添加延时避免请求过快
                time.sleep(0.5)
        
        print(f"\n总共下载了 {total_downloaded} 张图片")
        return total_downloaded
    
    def create_labels(self):
        """创建标签文件"""
        print("创建标签文件...")
        
        labels_dir = self.output_dir / "labels"
        labels_dir.mkdir(exist_ok=True)
        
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
            "data_type": "downloaded_demo",
            "created_date": "2024-12-11",
            "note": "这是从网络下载的演示数据，实际部署时需要替换为真实图片数据"
        }
        
        info_path = self.output_dir / "dataset_info.json"
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(dataset_info, f, indent=2, ensure_ascii=False)
        
        print(f"数据集信息已保存到: {info_path}")
    
    def create_readme(self):
        """创建说明文件"""
        readme_content = f"""
# 无人驾驶目标检测数据集 - 网络下载版本

## 数据集概述

- **总图片数量**: {self.target_images} 张（计划）
- **类别数量**: {len(self.categories)} 个
- **每类别图片数**: 约 {self.images_per_category} 张
- **图片格式**: JPEG
- **图片尺寸**: 640x480
- **标签格式**: YOLO格式
- **当前状态**: 网络下载演示数据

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
├── Car/                 # 车辆图片
├── Pedestrian/          # 行人图片  
├── Van/                 # 厢式车图片
├── Cyclist/             # 骑行者图片
├── Truck/               # 卡车图片
├── Misc/                # 其他图片
├── Tram/                # 有轨电车图片
├── Person_sitting/      # 坐姿人员图片
├── labels/              # 标签文件
├── dataset_info.json    # 数据集信息
└── README.md           # 说明文件
```

## 当前状态说明

这是一个**网络下载版本**的数据集，包含：
- 从网络下载的示例图片（使用Placeholder服务）
- YOLO格式的示例标签文件
- 完整的数据集元信息

## 实际部署说明

要获得更真实的图片数据，您可以：

1. **使用专业数据集**:
   - KITTI数据集: http://www.cvlibs.net/datasets/kitti/
   - Cityscapes数据集: https://www.cityscapes-dataset.com/
   - COCO数据集: https://cocodataset.org/

2. **使用图片API**:
   - Unsplash API
   - Pexels API
   - Pixabay API

3. **使用公司自有数据**:
   - 车辆摄像头录制数据
   - 标注系统导出数据

## 下一步行动

1. 评估当前下载数据的质量
2. 如需更高质量数据，考虑专业数据集
3. 完善标签标注
4. 准备模型训练

## 注意事项

- 当前图片为Placeholder服务的示例图片
- 实际部署需要真实场景图片
- 确保数据使用符合版权政策

---
*创建时间: 2024年12月*
*数据下载工具: AI目标检测系统图片下载器*
*状态: 网络下载演示版本*
"""
        
        readme_path = self.output_dir / "README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"说明文件已保存到: {readme_path}")
    
    def run(self):
        """运行图片下载"""
        print("="*60)
        print("开始从网络下载无人驾驶目标检测图片")
        print(f"目标数量: {self.target_images} 张图片")
        print(f"类别数量: {len(self.categories)} 个")
        print(f"输出目录: {self.output_dir}")
        print("="*60)
        
        # 创建目录结构
        self.create_category_directories()
        
        # 下载图片
        downloaded_count = self.download_sample_images()
        
        # 创建标签文件
        self.create_labels()
        
        # 创建数据集信息
        self.create_dataset_info()
        
        # 创建说明文件
        self.create_readme()
        
        print("\n" + "="*60)
        print("图片下载完成！")
        print(f"位置: {self.output_dir}")
        print(f"成功下载: {downloaded_count} 张图片")
        print("="*60)
        print("\n重要提示:")
        print("1. 当前为演示版本，使用Placeholder图片服务")
        print("2. 如需更真实数据，建议使用专业数据集")
        print("3. 详细说明请查看 README.md")

def main():
    """主函数"""
    downloader = SimpleImageDownloader()
    downloader.run()

if __name__ == "__main__":
    main()