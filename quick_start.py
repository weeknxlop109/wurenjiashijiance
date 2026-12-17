"""
快速启动脚本
用于快速启动AI目标检测系统
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path

def check_dependencies():
    """检查依赖库"""
    print("检查Python依赖...")
    
    required_packages = [
        'ultralytics',
        'torch',
        'PIL',
        'cv2'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'PIL':
                import PIL
            elif package == 'cv2':
                import cv2
            else:
                __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} (缺失)")
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies():
    """安装依赖库"""
    print("\n安装缺失的依赖...")
    
    packages = [
        'ultralytics',
        'torch',
        'torchvision',
        'Pillow',
        'opencv-python'
    ]
    
    for package in packages:
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"  ✓ 安装 {package}")
        except subprocess.CalledProcessError:
            print(f"  ✗ 安装 {package} 失败")

def open_frontend():
    """打开前端界面"""
    print("\n打开前端界面...")
    
    frontend_path = Path("frontend/index.html").absolute()
    if frontend_path.exists():
        webbrowser.open(str(frontend_path))
        print(f"  ✓ 已打开: {frontend_path}")
    else:
        print(f"  ✗ 前端文件不存在: {frontend_path}")

def show_usage():
    """显示使用说明"""
    print("\n" + "="*50)
    print("AI目标检测系统 - 使用说明")
    print("="*50)
    print("\n1. 前端界面:")
    print("   - 打开 frontend/index.html")
    print("   - 上传图片进行检测")
    print("   - 调整检测参数")
    print("\n2. 数据收集:")
    print("   - 运行 python simple_data_generator.py")
    print("   - 生成演示数据集")
    print("\n3. 模型训练:")
    print("   - 运行 python train_model.py --mode train")
    print("   - 训练YOLOv8模型")
    print("\n4. 模型预测:")
    print("   - 运行 python train_model.py --mode predict --image test.jpg")
    print("\n5. 完整演示:")
    print("   - 运行 python demo_solution.py")

def main():
    """主函数"""
    print("AI无人驾驶目标检测系统 - 快速启动")
    print("="*50)
    
    # 检查依赖
    missing = check_dependencies()
    
    if missing:
        print(f"\n发现缺失依赖: {', '.join(missing)}")
        response = input("是否现在安装？(y/n): ").lower().strip()
        if response == 'y':
            install_dependencies()
    
    # 显示使用说明
    show_usage()
    
    # 询问是否打开前端
    response = input("\n是否打开前端界面？(y/n): ").lower().strip()
    if response == 'y':
        open_frontend()
    
    print("\n快速启动完成！")

if __name__ == "__main__":
    main()