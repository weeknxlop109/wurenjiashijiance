"""
图片数据收集脚本
用于收集无人驾驶目标检测所需的训练数据
目标：150张图片，8个类别
"""

import os
import requests
from pathlib import Path
import json
import time
from typing import List, Dict
import random

class DataCollector:
    def __init__(self, output_dir: str = "dataset"):
        self.output_dir = Path(output_dir)
        self.images_dir = self.output_dir / "images"
        self.labels_dir = self.output_dir / "labels"
        
        # 创建目录结构
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.labels_dir.mkdir(parents=True, exist_ok=True)
        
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
        
    def download_from_kaggle(self):
        """从Kaggle下载KITTI数据集样本"""
        print("正在从Kaggle收集数据...")
        
        # 这里可以集成Kaggle API
        # 由于实际需要API密钥，我们使用模拟数据生成
        print("注意：实际使用时需要配置Kaggle API密钥")
        print("生成模拟数据集用于演示...")
        
        self.generate_simulated_data()
    
    def generate_simulated_data(self):
        """生成模拟数据集用于演示"""
        print(f"生成 {self.target_images} 张模拟图片数据...")
        
        # 为每个类别生成相应数量的图片
        images_per_category = self.target_images // len(self.categories)
        
        for class_id, category_name in self.categories.items():
            print(f"生成 {category_name} 类别数据...")
            
            for i in range(images_per_category):
                # 生成图片文件名
                image_name = f"{category_name}_{i+1:04d}.jpg"
                image_path = self.images_dir / image_name
                
                # 创建简单的占位图片
                self.create_placeholder_image(image_path, category_name, i+1)
                
                # 创建对应的标签文件
                label_name = f"{category_name}_{i+1:04d}.txt"
                label_path = self.labels_dir / label_name
                self.create_label_file(label_path, class_id, i+1)
        
        print(f"数据生成完成！共生成 {self.target_images} 张图片")
    
    def create_placeholder_image(self, image_path: Path, category: str, index: int):
        """创建占位图片"""
        try:
            from PIL import Image, ImageDraw, ImageFont
            import numpy as np
            
            # 创建不同颜色的图片
            colors = {
                "Car": [59, 130, 246],      # 蓝色
                "Pedestrian": [16, 185, 129], # 绿色
                "Van": [245, 158, 11],       # 橙色
                "Cyclist": [239, 68, 68],    # 红色
                "Truck": [147, 51, 234],     # 紫色
                "Misc": [107, 114, 128],     # 灰色
                "Tram": [236, 72, 153],      # 粉色
                "Person_sitting": [20, 184, 166] # 青色
            }
            
            color = colors.get(category, [128, 128, 128])
            
            # 创建图片
            img = Image.new('RGB', (640, 480), color=tuple(color))
            draw = ImageDraw.Draw(img)
            
            # 添加文字
            text = f"{category}\n样本 {index}"
            draw.text((200, 200), text, fill='white', font=None)
            
            # 保存图片
            img.save(image_path, 'JPEG', quality=85)
            
        except ImportError:
            print("警告：PIL库未安装，使用简单文本文件替代")
            # 创建简单文本文件
            with open(image_path.with_suffix('.txt'), 'w') as f:
                f.write(f"模拟图片 - {category} - 样本{index}")
    
    def create_label_file(self, label_path: Path, class_id: int, index: int):
        """创建YOLO格式标签文件"""
        # 生成随机的边界框坐标（归一化）
        import random
        
        # 生成合理的边界框
        x_center = random.uniform(0.2, 0.8)
        y_center = random.uniform(0.2, 0.8)
        width = random.uniform(0.1, 0.4)
        height = random.uniform(0.1, 0.4)
        
        # 写入YOLO格式：class_id x_center y_center width height
        with open(label_path, 'w') as f:
            f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
    
    def download_from_unsplash(self):
        """从Unsplash下载真实图片"""
        print("正在从Unsplash收集真实图片...")
        
        # Unsplash API示例（需要API密钥）
        # access_key = "your_unsplash_access_key"
        # query = "traffic road vehicle pedestrian"
        # per_page = 20
        
        # 这里我们使用模拟方式
        print("Unsplash API需要配置访问密钥")
        print("使用替代方案：生成合成数据...")
        
        self.generate_synthetic_data()
    
    def generate_synthetic_data(self):
        """生成合成数据"""
        print("生成合成交通场景数据...")
        
        # 这里可以使用OpenCV生成合成交通场景
        # 包括车辆、行人、道路等元素
        
        try:
            import cv2
            import numpy as np
            
            for i in range(self.target_images):
                # 创建合成图像
                img = np.zeros((480, 640, 3), dtype=np.uint8)
                
                # 添加道路背景
                img[300:, :] = [100, 100, 100]  # 灰色道路
                
                # 添加一些简单的几何形状代表车辆
                if i % 8 == 0:  # Car
                    cv2.rectangle(img, (100, 200), (300, 350), (255, 0, 0), -1)
                elif i % 8 == 1:  # Pedestrian
                    cv2.circle(img, (400, 250), 30, (0, 255, 0), -1)
                # ... 其他类别类似
                
                # 保存图像
                image_path = self.images_dir / f"synthetic_{i+1:04d}.jpg"
                cv2.imwrite(str(image_path), img)
                
                # 创建对应标签
                label_path = self.labels_dir / f"synthetic_{i+1:04d}.txt"
                self.create_label_file(label_path, i % 8, i+1)
            
            print(f"合成数据生成完成！共生成 {self.target_images} 张图片")
            
        except ImportError:
            print("OpenCV未安装，使用PIL生成简单图形")
            self.generate_pil_data()
    
    def generate_pil_data(self):
        """使用PIL生成数据"""
        print("使用PIL生成简单图形数据...")
        
        try:
            from PIL import Image, ImageDraw
            
            for i in range(self.target_images):
                # 创建简单图形
                img = Image.new('RGB', (640, 480), color='lightblue')
                draw = ImageDraw.Draw(img)
                
                # 根据类别绘制不同形状
                category = list(self.categories.values())[i % 8]
                
                if category == "Car":
                    draw.rectangle([100, 200, 300, 350], fill='blue')
                elif category == "Pedestrian":
                    draw.ellipse([380, 220, 420, 280], fill='green')
                # ... 其他类别
                
                # 保存图像
                image_path = self.images_dir / f"simple_{i+1:04d}.jpg"
                img.save(image_path)
                
                # 创建对应标签
                label_path = self.labels_dir / f"simple_{i+1:04d}.txt"
                self.create_label_file(label_path, i % 8, i+1)
            
            print(f"简单图形数据生成完成！共生成 {self.target_images} 张图片")
            
        except ImportError:
            print("请安装PIL库：pip install Pillow")
    
    def create_dataset_info(self):
        """创建数据集信息文件"""
        dataset_info = {
            "total_images": self.target_images,
            "categories": self.categories,
            "category_names_cn": self.category_names_cn,
            "image_format": "JPEG",
            "image_size": [640, 480],
            "label_format": "YOLO",
            "split": {
                "train": int(self.target_images * 0.8),
                "val": int(self.target_images * 0.2)
            }
        }
        
        info_path = self.output_dir / "dataset_info.json"
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(dataset_info, f, indent=2, ensure_ascii=False)
        
        print(f"数据集信息已保存到: {info_path}")
    
    def run(self, method: str = "simulated"):
        """运行数据收集"""
        print("="*50)
        print("开始数据收集...")
        print("="*50)
        
        if method == "kaggle":
            self.download_from_kaggle()
        elif method == "unsplash":
            self.download_from_unsplash()
        elif method == "synthetic":
            self.generate_synthetic_data()
        else:
            self.generate_simulated_data()
        
        self.create_dataset_info()
        
        print("="*50)
        print("数据收集完成！")
        print(f"输出目录: {self.output_dir}")
        print(f"图片目录: {self.images_dir}")
        print(f"标签目录: {self.labels_dir}")
        print("="*50)

def main():
    """主函数"""
    collector = DataCollector()
    
    print("请选择数据收集方式：")
    print("1. 模拟数据（推荐用于演示）")
    print("2. 合成数据（使用OpenCV生成）")
    print("3. 简单图形（使用PIL生成）")
    
    choice = input("请输入选择 (1-3，默认1): ").strip() or "1"
    
    methods = {
        "1": "simulated",
        "2": "synthetic", 
        "3": "simple"
    }
    
    method = methods.get(choice, "simulated")
    collector.run(method)

if __name__ == "__main__":
    main()