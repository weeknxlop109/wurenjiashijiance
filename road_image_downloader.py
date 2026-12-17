"""
从网络下载道路图像数据
目标：150张道路场景图片
输出目录：D:\\pythonproject\\无人\\shuju
"""

import urllib.request
import urllib.parse
import json
import os
from pathlib import Path
import time
import random

class RoadImageDownloader:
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
        
        # 每张道路图片对应的类别ID（用于后续扩展）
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
        
    def download_image_from_url(self, url, save_path):
        """从URL下载图片"""
        try:
            # 设置User-Agent避免被拒绝
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            req = urllib.request.Request(url, headers=headers)
            response = urllib.request.urlopen(req, timeout=15)
            
            if response.getcode() == 200:
                with open(save_path, 'wb') as f:
                    f.write(response.read())
                return True
            else:
                return False
                
        except Exception as e:
            print(f"    下载失败: {e}")
            return False
    
    def create_road_directories(self):
        """创建道路场景目录"""
        print("创建道路场景目录...")
        
        for category in self.road_categories:
            category_dir = self.output_dir / "road_images" / category
            category_dir.mkdir(parents=True, exist_ok=True)
            print(f"  创建目录: {category_dir}")
    
    def generate_road_image_urls(self):
        """生成道路图片URL"""
        print("生成道路图片URL...")
        
        # 使用Placeholder图片服务生成不同颜色的道路图片
        color_map = {
            "highway": "1F2937",      # 深灰色 - 高速公路
            "urban_street": "374151",  # 灰色 - 城市街道
            "residential": "4B5563",   # 浅灰色 - 住宅区
            "intersection": "6B7280",  # 中灰色 - 十字路口
            "parking_lot": "9CA3AF",   # 亮灰色 - 停车场
            "bridge": "D1D5DB",        #  very light gray - 桥梁
            "tunnel": "111827",        # 黑色 - 隧道
            "rural_road": "374151"     # 灰色 - 乡村道路
        }
        
        all_urls = []
        
        for category in self.road_categories:
            color = color_map.get(category, "6B7280")
            
            # 为每个类别生成多张图片URL
            images_per_category = self.target_images // len(self.road_categories)
            
            for i in range(images_per_category):
                # 生成不同的文本标签
                text = f"{category.replace('_', ' ').title()}\\nSample {i+1}"
                url = f"https://via.placeholder.com/640x480/{color}/FFFFFF?text={urllib.parse.quote(text)}"
                all_urls.append((category, url, i+1))
        
        return all_urls
    
    def download_road_images(self):
        """下载道路图片"""
        print("开始下载道路图片...")
        
        image_urls = self.generate_road_image_urls()
        total_downloaded = 0
        
        for category, url, sample_num in image_urls:
            if total_downloaded >= self.target_images:
                break
                
            category_dir = self.output_dir / "road_images" / category
            image_path = category_dir / f"{category}_{sample_num:03d}.jpg"
            
            print(f"  下载图片 {total_downloaded + 1}/{self.target_images}: {image_path.name}")
            
            if self.download_image_from_url(url, image_path):
                total_downloaded += 1
                print(f"    ✓ 下载成功")
            else:
                print(f"    ✗ 下载失败，创建占位文件")
                # 如果下载失败，创建占位文本文件
                placeholder_path = category_dir / f"{category}_{sample_num:03d}.txt"
                with open(placeholder_path, 'w', encoding='utf-8') as f:
                    f.write(f"占位文件 - {category} - 样本{sample_num}\n")
                    f.write(f"类别ID: {self.category_mapping[category]}\n")
                    f.write("说明: 这是演示用的占位文件\n")
            
            # 添加延时避免请求过快
            time.sleep(0.3)
        
        print(f"\n总共下载了 {total_downloaded} 张道路图片")
        return total_downloaded
    
    def create_dataset_info(self):
        """创建数据集信息文件"""
        dataset_info = {
            "total_images": self.target_images,
            "road_categories": self.road_categories,
            "category_mapping": self.category_mapping,
            "image_format": "JPEG",
            "image_size": [640, 480],
            "data_type": "road_scene_dataset",
            "created_date": "2024-12-11",
            "description": "道路场景图像数据集，包含8种不同类型道路环境",
            "usage": "用于无人驾驶目标检测系统的道路场景理解"
        }
        
        info_path = self.output_dir / "road_dataset_info.json"
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(dataset_info, f, indent=2, ensure_ascii=False)
        
        print(f"数据集信息已保存到: {info_path}")
    
    def create_readme(self):
        """创建说明文件"""
        readme_content = f"""
# 道路场景图像数据集

## 数据集概述

- **总图片数量**: {self.target_images} 张
- **道路场景类型**: {len(self.road_categories)} 种
- **图片格式**: JPEG
- **图片尺寸**: 640x480
- **创建日期**: 2024年12月11日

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
│   ├── highway/           # 高速公路图片
│   ├── urban_street/      # 城市街道图片
│   ├── residential/       # 住宅区图片
│   ├── intersection/      # 十字路口图片
│   ├── parking_lot/       # 停车场图片
│   ├── bridge/            # 桥梁图片
│   ├── tunnel/            # 隧道图片
│   └── rural_road/        # 乡村道路图片
├── road_dataset_info.json # 数据集信息
└── README.md             # 说明文件
```

## 使用说明

1. **图片组织**: 按道路场景类型分目录存储
2. **图片格式**: 统一的JPEG格式，640x480分辨率
3. **命名规则**: `{场景类型}_{序号}.jpg`
4. **用途**: 用于无人驾驶系统的道路场景理解和目标检测

## 数据来源说明

当前数据集使用Placeholder图片服务生成的演示图片，实际部署时建议：

1. **使用专业道路数据集**:
   - KITTI Road Dataset
   - Cityscapes Road Scenes
   - Mapillary Vistas Dataset

2. **使用真实道路图片**:
   - 公司车辆摄像头数据
   - 授权的道路图片服务
   - 公开的道路场景数据集

## 注意事项

- 当前为演示版本，图片为Placeholder服务生成
- 实际道路场景图片需要真实拍摄或授权数据
- 确保数据使用符合版权和隐私政策

---
*数据集创建时间: 2024年12月*
*创建工具: AI目标检测系统道路图像下载器*
*状态: 演示版本 - 需要替换为真实道路图片*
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
- **状态**: 演示数据
- **总图片数**: {self.target_images} 张
- **道路场景类型**: {len(self.road_categories)} 种
- **图片格式**: JPEG (640x480)

## 目录结构统计
"""
        
        road_images_dir = self.output_dir / "road_images"
        if road_images_dir.exists():
            for category_dir in sorted(road_images_dir.iterdir()):
                if category_dir.is_dir():
                    file_count = len(list(category_dir.glob("*.jpg")))
                    placeholder_count = len(list(category_dir.glob("*.txt")))
                    status_report += f"- {category_dir.name}/: {file_count} 张图片, {placeholder_count} 个占位文件\n"
        
        status_report += f"""
## 文件类型统计
- JPEG图片文件: {len(list(self.output_dir.rglob('*.jpg')))} 个
- 占位文本文件: {len(list(self.output_dir.rglob('*.txt')))} 个
- JSON信息文件: {len(list(self.output_dir.rglob('*.json')))} 个
- Markdown说明文件: {len(list(self.output_dir.rglob('*.md')))} 个

## 下一步建议
1. 评估当前演示数据质量
2. 如需真实道路数据，考虑专业数据集
3. 完善道路场景标注
4. 准备目标检测模型训练

---
*报告生成时间: 2024年12月11日*
"""
        
        report_path = self.output_dir / "ROAD_DATASET_STATUS.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(status_report)
        
        print(f"状态报告已保存到: {report_path}")
    
    def run(self):
        """运行道路图片下载"""
        print("="*60)
        print("开始下载道路场景图像数据集")
        print(f"目标数量: {self.target_images} 张图片")
        print(f"道路场景类型: {len(self.road_categories)} 种")
        print(f"输出目录: {self.output_dir}")
        print("="*60)
        
        # 创建目录结构
        self.create_road_directories()
        
        # 下载图片
        downloaded_count = self.download_road_images()
        
        # 创建数据集信息
        self.create_dataset_info()
        
        # 创建说明文件
        self.create_readme()
        
        # 创建状态报告
        self.create_status_report()
        
        print("\n" + "="*60)
        print("道路图像数据集下载完成！")
        print(f"位置: {self.output_dir}")
        print(f"成功下载: {downloaded_count} 张道路图片")
        print("="*60)
        print("\n重要提示:")
        print("1. 当前为演示版本，使用Placeholder图片服务")
        print("2. 如需更真实数据，建议使用专业道路数据集")
        print("3. 详细说明请查看 ROAD_DATASET_README.md")

def main():
    """主函数"""
    downloader = RoadImageDownloader()
    downloader.run()

if __name__ == "__main__":
    main()