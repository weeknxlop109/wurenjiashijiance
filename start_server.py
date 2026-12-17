"""
启动脚本 - 无人驾驶目标检测系统
一键启动 Flask 后端服务

默认端口 5050（5000 可能被其他项目占用）。
若 5050 也被占用，会自动顺延尝试 5051~5060。
也可通过环境变量 PORT 指定端口，例如：set PORT=5080 && python start_server.py
"""
import os
import sys
import socket
import subprocess
import threading
import time
import webbrowser
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent
APP_FILE = PROJECT_ROOT / "app.py"
DEFAULT_PORT = int(os.environ.get("PORT", 5050))


def check_port_available(port):
    """检查端口是否可用"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(('127.0.0.1', port))
            return True
        except OSError:
            return False


def find_available_port(start_port, max_tries=10):
    """从 start_port 开始找第一个可用端口"""
    for port in range(start_port, start_port + max_tries):
        if check_port_available(port):
            return port
    return None


def check_dependencies():
    """检查依赖是否已安装"""
    required = ["flask", "flask_cors", "PIL", "numpy"]
    missing = []

    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)

    if missing:
        print(f"[错误] 缺少依赖：{', '.join(missing)}")
        print(f"请运行：pip install {' '.join(missing)}")
        return False

    return True


def start_server():
    """启动 Flask 服务器"""
    print("=" * 60)
    print("无人驾驶目标检测系统 - 启动中...")
    print("=" * 60)

    # 检查依赖
    if not check_dependencies():
        input("\n按回车键退出...")
        sys.exit(1)

    # 找可用端口
    port = find_available_port(DEFAULT_PORT)
    if port is None:
        print(f"[错误] 端口 {DEFAULT_PORT}~{DEFAULT_PORT + 9} 全部被占用")
        input("\n按回车键退出...")
        sys.exit(1)

    if port != DEFAULT_PORT:
        print(f"\n[警告] 端口 {DEFAULT_PORT} 已被占用，改用端口 {port}")

    print(f"\n[信息] 项目目录：{PROJECT_ROOT}")
    print(f"[信息] 应用文件：{APP_FILE}")
    print(f"[信息] 启动地址：http://localhost:{port}")
    print("=" * 60)

    # 通过环境变量把端口传给 app.py
    env = os.environ.copy()
    env["PORT"] = str(port)

    # 在浏览器中打开页面（延迟 2 秒等待服务器启动）
    def open_browser():
        time.sleep(2)
        webbrowser.open(f"http://localhost:{port}")

    threading.Thread(target=open_browser, daemon=True).start()

    # 启动服务器（使用当前虚拟环境的 Python）
    print("\n正在启动服务...\n")
    subprocess.run([sys.executable, str(APP_FILE)], cwd=str(PROJECT_ROOT), env=env)


if __name__ == "__main__":
    start_server()