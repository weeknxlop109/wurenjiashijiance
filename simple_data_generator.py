"""
简化版数据生成脚本
用于生成无人驾驶目标检测的演示数据
"""

import os
from pathlib import Path
import json
import random

def create_directory_structure():
    """创建目录结构"""
    base_dir = Path("dataset")
    
    # 创建主要目录
    dirs = [
        base_dir / "images" / "train",
        base_dir / "images" / "val", 
        base_dir / "labels" / "train",
        base_dir / "labels" / "val"
    ]
    
    for dir_path in dirs:
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"创建目录: {dir_path}")

def generate_simple_labels():
    """生成简单的标签文件"""
    categories = {
        0: "Car",
        1: "Pedestrian", 
        2: "Van",
        3: "Cyclist",
        4: "Truck",
        5: "Misc",
        6: "Tram",
        7: "Person_sitting"
    }
    
    # 生成训练集标签
    train_labels_dir = Path("dataset/labels/train")
    for i in range(120):  # 80% of 150
        class_id = i % 8
        label_path = train_labels_dir / f"train_{i+1:04d}.txt"
        
        # 生成随机但合理的边界框
        x_center = random.uniform(0.2, 0.8)
        y_center = random.uniform(0.2, 0.8)
        width = random.uniform(0.1, 0.4)
        height = random.uniform(0.1, 0.4)
        
        with open(label_path, 'w') as f:
            f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
    
    # 生成验证集标签
    val_labels_dir = Path("dataset/labels/val")
    for i in range(30):  # 20% of 150
        class_id = i % 8
        label_path = val_labels_dir / f"val_{i+1:04d}.txt"
        
        x_center = random.uniform(0.2, 0.8)
        y_center = random.uniform(0.2, 0.8)
        width = random.uniform(0.1, 0.4)
        height = random.uniform(0.1, 0.4)
        
        with open(label_path, 'w') as f:
            f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")

def create_dataset_info():
    """创建数据集信息文件"""
    dataset_info = {
        "total_images": 150,
        "train_images": 120,
        "val_images": 30,
        "categories": {
            "0": "Car",
            "1": "Pedestrian", 
            "2": "Van",
            "3": "Cyclist",
            "4": "Truck",
            "5": "Misc",
            "6": "Tram",
            "7": "Person_sitting"
        },
        "image_format": "JPEG",
        "label_format": "YOLO",
        "split_ratio": "80/20"
    }
    
    info_path = Path("dataset/dataset_info.json")
    with open(info_path, 'w', encoding='utf-8') as f:
        json.dump(dataset_info, f, indent=2, ensure_ascii=False)
    
    print(f"数据集信息已保存到: {info_path}")

def create_sample_images():
    """创建示例图片（简单文本文件）"""
    # 由于没有图像处理库，我们创建简单的文本文件作为占位符
    train_images_dir = Path("dataset/images/train")
    val_images_dir = Path("dataset/images/val")
    
    # 创建训练集图片占位符
    for i in range(120):
        img_path = train_images_dir / f"train_{i+1:04d}.txt"
        with open(img_path, 'w') as f:
            f.write(f"训练集图片占位符 {i+1}")
    
    # 创建验证集图片占位符
    for i in range(30):
        img_path = val_images_dir / f"val_{i+1:04d}.txt"
        with open(img_path, 'w') as f:
            f.write(f"验证集图片占位符 {i+1}")

def main():
    """主函数"""
    print("="*50)
    print("开始生成演示数据集...")
    print("="*50)
    
    # 创建目录结构
    create_directory_structure()
    
    # 生成标签文件
    print("生成标签文件...")
    generate_simple_labels()
    
    # 创建数据集信息
    print("创建数据集信息...")
    create_dataset_info()
    
    # 创建示例图片
    print("创建示例图片...")
    create_sample_images()
    
    print("="*50)
    print("数据集生成完成！")
    print("总图片数量: 150 (训练集: 120, 验证集: 30)")
    print("类别数量: 8")
    print("="*50)

if __name__ == "__main__":
    main()