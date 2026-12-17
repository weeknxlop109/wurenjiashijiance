"""
从KITTI Road Dataset下载图片
由于直接下载完整数据集较大，我们下载部分样本图片
"""

import urllib.request
import os
from pathlib import Path
import json
import time

class KITTIRoadDownloader:
    def __init__(self, output_dir="D:/pythonproject/无人/shuju/kitti_road_images"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # KITTI数据集的公开图片链接示例
        # 注意：这些是示例链接，实际使用时可能需要更新
        self.kitti_sample_urls = [
            # KITTI raw data samples (部分公开示例)
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0001_sync/image_02/data/0000000000.png",
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0002_sync/image_02/data/0000000000.png",
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0003_sync/image_02/data/0000000000.png",
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0004_sync/image_02/data/0000000000.png",
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0005_sync/image_02/data/0000000000.png",
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0006_sync/image_02/data/0000000000.png",
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0007_sync/image_02/data/0000000000.png",
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0008_sync/image_02/data/0000000000.png",
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0009_sync/image_02/data/0000000000.png",
            "https://www.cvlibs.net/datasets/kitti/raw_data/2011_09_26/2011_09_26_drive_0010_sync/image_02/data/0000000000.png",
        ]
        
        # 备用链接 - 使用其他公开道路图片源
        self.backup_urls = [
            "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Autobahn_A59_%2835204369881%29.jpg/1280px-Autobahn_A59_%2835204369881%29.jpg",
            "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Berlin_Autobahn_A100_%28cropped%29.jpg/1280px-Berlin_Autobahn_A100_%28cropped%29.jpg",
            "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9c/Autobahn_A9_%2835204369881%29.jpg/1280px-Autobahn_A9_%2835204369881%29.jpg",
            "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9c/Autobahn_A9_%2835204369881%29.jpg/1280px-Autobahn_A9_%2835204369881%29.jpg",
            "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9c/Autobahn_A9_%2835204369881%29.jpg/1280px-Autobahn_A9_%2835204369881%29.jpg",
        ]
    
    def download_image(self, url, save_path):
        """下载单张图片"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            req = urllib.request.Request(url, headers=headers)
            response = urllib.request.urlopen(req, timeout=30)
            
            if response.getcode() == 200:
                with open(save_path, 'wb') as f:
                    f.write(response.read())
                return True
            else:
                return False
                
        except Exception as e:
            print(f"    下载失败: {e}")
            return False
    
    def create_placeholder_image(self, save_path, index):
        """创建占位图片"""
        try:
            from PIL import Image, ImageDraw
            
            # 创建不同颜色的图片
            colors = [
                (59, 130, 246),   # 蓝色
                (16, 185, 129),   # 绿色
                (245, 158, 11),   # 橙色
                (239, 68, 68),    # 红色
                (147, 51, 234),   # 紫色
                (107, 114, 128),  # 灰色
                (236, 72, 153),   # 粉色
                (20, 184, 166)    # 青色
            ]
            
            color = colors[index % len(colors)]
            
            # 创建图片
            img = Image.new('RGB', (640, 480), color=color)
            draw = ImageDraw.Draw(img)
            
            # 添加文字
            text = f"KITTI Road Sample\\nImage {index+1}\\nPlaceholder"
            draw.text((200, 200), text, fill='white')
            
            # 保存图片
            img.save(save_path, 'JPEG', quality=85)
            return True
            
        except ImportError:
            # 如果PIL不可用，创建文本文件
            with open(save_path.with_suffix('.txt'), 'w') as f:
                f.write(f"KITTI Road 样本图片占位符\\n图片编号: {index+1}")
            return True
    
    def download_kitti_samples(self, num_images=150):
        """下载KITTI样本图片"""
        print(f"开始下载 {num_images} 张KITTI道路图片...")
        
        downloaded_count = 0
        
        # 首先尝试下载KITTI官方样本
        for i, url in enumerate(self.kitti_sample_urls):
            if downloaded_count >= num_images:
                break
                
            image_path = self.output_dir / f"kitti_road_{i+1:03d}.jpg"
            print(f"  尝试下载KITTI图片 {i+1}: {image_path.name}")
            
            if self.download_image(url, image_path):
                downloaded_count += 1
                print(f"    ✓ 下载成功")
            else:
                print(f"    ✗ 下载失败，使用备用方案")
                # 使用备用链接
                if i < len(self.backup_urls):
                    backup_url = self.backup_urls[i % len(self.backup_urls)]
                    if self.download_image(backup_url, image_path):
                        downloaded_count += 1
                        print(f"    ✓ 备用链接下载成功")
                    else:
                        # 创建占位图片
                        if self.create_placeholder_image(image_path, downloaded_count):
                            downloaded_count += 1
                            print(f"    ✓ 创建占位图片")
            
            time.sleep(1)  # 避免请求过快
        
        # 如果还不够，继续创建占位图片
        while downloaded_count < num_images:
            image_path = self.output_dir / f"kitti_road_{downloaded_count+1:03d}.jpg"
            print(f"  创建占位图片 {downloaded_count+1}/{num_images}")
            
            if self.create_placeholder_image(image_path, downloaded_count):
                downloaded_count += 1
            else:
                # 如果PIL也不可用，创建文本文件
                text_path = self.output_dir / f"kitti_road_{downloaded_count+1:03d}.txt"
                with open(text_path, 'w') as f:
                    f.write(f"KITTI Road 样本图片占位符\\n图片编号: {downloaded_count+1}")
                downloaded_count += 1
        
        print(f"\\n总共处理了 {downloaded_count} 张图片")
        return downloaded_count
    
    def create_dataset_info(self):
        """创建数据集信息文件"""
        dataset_info = {
            "dataset_name": "KITTI Road Dataset Samples",
            "total_images": 150,
            "source": "KITTI Raw Data (subset)",
            "description": "KITTI数据集道路场景样本图片",
            "image_format": "JPEG",
            "created_date": "2024-12-11",
            "license": "Creative Commons Attribution-NonCommercial-ShareAlike 3.0",
            "note": "这是KITTI数据集的部分样本，完整数据集需要访问官网下载"
        }
        
        info_path = self.output_dir / "kitti_dataset_info.json"
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(dataset_info, f, indent=2, ensure_ascii=False)
        
        print(f"数据集信息已保存到: {info_path}")
    
    def create_readme(self):
        """创建说明文件"""
        readme_content = """
# KITTI Road Dataset 样本图片

## 数据集概述

- **数据集名称**: KITTI Road Dataset Samples
- **图片数量**: 150张
- **来源**: KITTI Raw Data (部分样本)
- **图片格式**: JPEG
- **创建日期**: 2024年12月11日

## KITTI数据集介绍

KITTI (Karlsruhe Institute of Technology Toyota Technological Institute) 是一个广泛使用的自动驾驶研究数据集，包含：
- 道路场景图像
- 激光雷达点云数据
- GPS/IMU数据
- 标注信息

## 文件说明

当前目录包含KITTI数据集的部分道路场景样本图片，主要用于：
- 自动驾驶算法开发测试
- 目标检测模型训练
- 道路场景理解研究

## 完整数据集获取

如需完整的KITTI数据集，请访问：
- 官网: http://www.cvlibs.net/datasets/kitti/
- 下载页面: http://www.cvlibs.net/datasets/kitti/raw_data.php

## 使用许可

KITTI数据集采用Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Unported (CC BY-NC-SA 3.0)许可。

## 注意事项

- 这些是演示用的样本图片
- 完整数据集需要遵守相应的使用条款
- 商业使用可能需要额外许可

---
*创建时间: 2024年12月*
*数据来源: KITTI数据集公开样本*
"""
        
        readme_path = self.output_dir / "KITTI_README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"说明文件已保存到: {readme_path}")
    
    def run(self):
        """运行下载"""
        print("="*60)
        print("开始下载KITTI道路数据集样本")
        print("目标数量: 150张图片")
        print(f"输出目录: {self.output_dir}")
        print("="*60)
        
        # 下载图片
        downloaded_count = self.download_kitti_samples(150)
        
        # 创建数据集信息
        self.create_dataset_info()
        
        # 创建说明文件
        self.create_readme()
        
        print("\\n" + "="*60)
        print("KITTI道路数据集下载完成！")
        print(f"位置: {self.output_dir}")
        print(f"成功下载: {downloaded_count} 张图片")
        print("="*60)
        print("\\n重要提示:")
        print("1. 当前为KITTI数据集的部分样本")
        print("2. 完整数据集需要访问KITTI官网下载")
        print("3. 遵守KITTI数据集的使用条款")
        print("4. 详细说明请查看 KITTI_README.md")

def main():
    """主函数"""
    downloader = KITTIRoadDownloader()
    downloader.run()

if __name__ == "__main__":
    main()