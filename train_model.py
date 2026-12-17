"""
YOLOv8模型训练脚本
用于无人驾驶目标检测项目
"""

import os
import sys
import yaml
import torch
from pathlib import Path
import argparse
from datetime import datetime

def check_environment():
    """检查训练环境"""
    print("="*50)
    print("检查训练环境...")
    print("="*50)
    
    # 检查Python版本
    python_version = sys.version
    print(f"Python版本: {python_version}")
    
    # 检查PyTorch
    try:
        import torch
        print(f"PyTorch版本: {torch.__version__}")
        print(f"CUDA可用: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"CUDA版本: {torch.version.cuda}")
            print(f"GPU设备数量: {torch.cuda.device_count()}")
            print(f"当前GPU: {torch.cuda.get_device_name()}")
    except ImportError:
        print("错误：PyTorch未安装")
        return False
    
    # 检查Ultralytics
    try:
        import ultralytics
        print(f"Ultralytics版本: {ultralytics.__version__}")
    except ImportError:
        print("错误：Ultralytics未安装")
        print("请运行: pip install ultralytics")
        return False
    
    print("环境检查完成！")
    return True

def prepare_dataset():
    """准备数据集"""
    print("="*50)
    print("准备数据集...")
    print("="*50)
    
    # 检查数据集目录
    dataset_path = Path("./dataset")
    if not dataset_path.exists():
        print("数据集目录不存在，正在创建...")
        dataset_path.mkdir(exist_ok=True)
        
        # 创建子目录
        (dataset_path / "images" / "train").mkdir(parents=True, exist_ok=True)
        (dataset_path / "images" / "val").mkdir(parents=True, exist_ok=True)
        (dataset_path / "labels" / "train").mkdir(parents=True, exist_ok=True)
        (dataset_path / "labels" / "val").mkdir(parents=True, exist_ok=True)
        
        print("数据集目录结构创建完成")
    
    # 检查图片数量
    train_images = list((dataset_path / "images" / "train").glob("*.jpg"))
    val_images = list((dataset_path / "images" / "val").glob("*.jpg"))
    
    print(f"训练集图片数量: {len(train_images)}")
    print(f"验证集图片数量: {len(val_images)}")
    
    if len(train_images) == 0 or len(val_images) == 0:
        print("警告：数据集为空，请运行数据收集脚本")
        return False
    
    print("数据集准备完成！")
    return True

def train_model(config_path: str, epochs: int = 100, img_size: int = 640, device: str = "auto"):
    """训练模型"""
    print("="*50)
    print("开始模型训练...")
    print("="*50)
    
    try:
        from ultralytics import YOLO
        
        # 加载配置
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # 确定设备
        if device == "auto":
            device = "0" if torch.cuda.is_available() else "cpu"
        
        print(f"训练设备: {device}")
        print(f"训练轮数: {epochs}")
        print(f"图像尺寸: {img_size}")
        
        # 加载模型
        print("加载预训练模型...")
        model = YOLO(config['model'])
        
        # 开始训练
        print("启动训练...")
        results = model.train(
            data=config_path,
            epochs=epochs,
            imgsz=img_size,
            device=device,
            batch_size=config.get('batch_size', 16),
            project='runs/train',
            name='yolov8_kitti',
            exist_ok=True
        )
        
        print("训练完成！")
        print(f"模型保存在: {results.save_dir}")
        
        return results
        
    except Exception as e:
        print(f"训练失败: {str(e)}")
        return None

def validate_model(model_path: str, data_config: str):
    """验证模型"""
    print("="*50)
    print("验证模型性能...")
    print("="*50)
    
    try:
        from ultralytics import YOLO
        
        # 加载训练好的模型
        model = YOLO(model_path)
        
        # 验证模型
        results = model.val(data=data_config)
        
        print("验证完成！")
        print(f"mAP50: {results.box.map50}")
        print(f"mAP50-95: {results.box.map}")
        
        return results
        
    except Exception as e:
        print(f"验证失败: {str(e)}")
        return None

def predict_image(model_path: str, image_path: str, conf_threshold: float = 0.5):
    """单张图片预测"""
    print("="*50)
    print("执行图片预测...")
    print("="*50)
    
    try:
        from ultralytics import YOLO
        
        # 加载模型
        model = YOLO(model_path)
        
        # 执行预测
        results = model.predict(
            source=image_path,
            conf=conf_threshold,
            save=True,
            project='runs/predict',
            name='test'
        )
        
        print("预测完成！")
        print(f"结果保存在: runs/predict/test")
        
        # 打印检测结果
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                print(f"检测到 {len(boxes)} 个目标:")
                for box in boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    print(f"  - 类别 {class_id}: {confidence:.3f}")
        
        return results
        
    except Exception as e:
        print(f"预测失败: {str(e)}")
        return None

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='YOLOv8模型训练脚本')
    parser.add_argument('--mode', choices=['train', 'val', 'predict'], 
                       default='train', help='运行模式')
    parser.add_argument('--config', default='yolov8n-kitti.yaml', 
                       help='配置文件路径')
    parser.add_argument('--model', default='best.pt', 
                       help='模型路径')
    parser.add_argument('--image', help='预测图片路径')
    parser.add_argument('--epochs', type=int, default=100, 
                       help='训练轮数')
    parser.add_argument('--imgsz', type=int, default=640, 
                       help='图像尺寸')
    parser.add_argument('--device', default='auto', 
                       help='训练设备')
    
    args = parser.parse_args()
    
    # 检查环境
    if not check_environment():
        return
    
    if args.mode == 'train':
        # 准备数据集
        if not prepare_dataset():
            return
        
        # 训练模型
        train_model(args.config, args.epochs, args.imgsz, args.device)
        
    elif args.mode == 'val':
        # 验证模型
        validate_model(args.model, args.config)
        
    elif args.mode == 'predict':
        # 预测图片
        if not args.image:
            print("请指定图片路径: --image path/to/image.jpg")
            return
        
        predict_image(args.model, args.image)

if __name__ == "__main__":
    main()