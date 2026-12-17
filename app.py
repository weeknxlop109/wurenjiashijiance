"""
Flask 后端 API 服务 - 无人驾驶目标检测系统
提供图片上传和 YOLOv8 检测接口
"""
import os
import io
import time
import json
import base64
import uuid
from datetime import datetime
from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# 尝试导入 ultralytics，如果不可用则使用模拟模式
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    print("[警告] ultralytics 未安装，将使用模拟检测模式")

app = Flask(__name__, static_folder='frontend', static_url_path='')
CORS(app)  # 允许跨域请求

# 检测记录存储目录
DETECTED_DIR = Path(__file__).parent / "detected_images"
DETECTED_DIR.mkdir(exist_ok=True)

# SQLite 图片数据库模块（存储检测记录元数据）
import database
# 一次性迁移：把数据库建立之前的历史图片补录到数据库
database.sync_files_from_disk(DETECTED_DIR)

# 全局变量存储模型
model = None
MODEL_LOADED = False
MODEL_NAME = None          # 当前加载的模型文件名
MODEL_TYPE = None          # "kitti"（8 类微调模型）或 "coco"（COCO 预训练模型）
MODEL_METRICS = {}         # 验证集评估指标（eval_metrics.json）

# 8 个类别映射（与 yolov8n-kitti.yaml 一致）
CLASS_NAMES = {
    0: "Car",
    1: "Pedestrian",
    2: "Van",
    3: "Cyclist",
    4: "Truck",
    5: "Misc",
    6: "Tram",
    7: "Person_sitting"
}

CLASS_COLORS = {
    0: "#3b82f6",  # Car - 蓝色
    1: "#10b981",  # Pedestrian - 绿色
    2: "#8b5cf6",  # Van - 紫色
    3: "#f59e0b",  # Cyclist - 橙色
    4: "#ef4444",  # Truck - 红色
    5: "#6b7280",  # Misc - 灰色
    6: "#ec4899",  # Tram - 粉色
    7: "#14b8a6"   # Person_sitting - 青色
}

# COCO 预训练模型类别 → 项目 KITTI 8 类的映射
# 不在映射表中的 COCO 类别（如 chair、dog 等）将被忽略，避免误报
COCO_TO_KITTI = {
    "car": 0,            # Car
    "person": 1,         # Pedestrian
    "bus": 2,            # Van（大客车归为厢式车）
    "bicycle": 3,        # Cyclist
    "motorcycle": 3,     # Cyclist
    "truck": 4,          # Truck
    "traffic light": 5,  # Misc
    "stop sign": 5,      # Misc
    "train": 6,          # Tram
}


def load_metrics():
    """读取验证集评估指标（eval_metrics.json）"""
    metrics_file = Path(__file__).parent / "eval_metrics.json"
    if metrics_file.exists():
        try:
            with open(metrics_file, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception as e:
            print(f"[警告] 读取评估指标失败：{e}")
    return {}


def load_model():
    """加载 YOLOv8 模型（优先加载 8 类道路目标微调模型）"""
    global model, MODEL_LOADED, MODEL_NAME, MODEL_TYPE, MODEL_METRICS

    if MODEL_LOADED:
        return model

    if not YOLO_AVAILABLE:
        print("[警告] ultralytics 不可用，使用模拟模式")
        return None

    # 优先级：8 类微调模型 > COCO 预训练大模型 > 小模型
    candidates = [
        ("kitti_best.pt", "微调"),
        ("runs/detect/runs/kitti/v8s_finetune/weights/best.pt", "微调"),
        ("runs/kitti/v8s_finetune/weights/best.pt", "微调"),
        ("yolov8m.pt", "COCO"),
        ("yolov8s.pt", "COCO"),
        ("yolov8n.pt", "COCO"),
    ]

    for model_path, tag in candidates:
        if os.path.exists(model_path):
            try:
                # 检查文件大小，避免加载损坏的缓存文件
                file_size = os.path.getsize(model_path)
                if file_size < 1000000:  # 小于 1MB 可能是损坏的
                    print(f"[警告] 模型文件 {model_path} 太小 ({file_size} bytes)，可能已损坏，跳过")
                    continue

                loaded = YOLO(model_path)
                is_kitti = len(loaded.names) == 8
                model = loaded
                MODEL_LOADED = True
                MODEL_NAME = "YOLOv8s-KITTI" if is_kitti else os.path.basename(model_path).replace(".pt", "")
                MODEL_TYPE = "kitti" if is_kitti else "coco"
                MODEL_METRICS = load_metrics()
                print(f"[成功] 加载模型：{model_path}（{tag}，{len(loaded.names)} 类）")
                return model
            except Exception as e:
                print(f"[错误] 加载模型失败 {model_path}: {e}")

    # 如果本地没有模型或模型损坏，直接使用模拟模式
    print("[信息] 未找到可用的本地模型，将使用模拟检测模式")
    return None


def simulate_detection(image_data, confidence_threshold=0.5, iou_threshold=0.45, categories=None):
    """模拟检测结果（当模型不可用时使用）"""
    import random
    
    # 随机生成 1-5 个检测框
    num_detections = random.randint(1, 5)
    detections = []
    
    for _ in range(num_detections):
        # 随机选择类别
        class_id = random.choice(list(CLASS_NAMES.keys()))
        class_name = CLASS_NAMES[class_id]
        
        # 如果指定了类别过滤，只返回匹配的类别
        if categories and class_name not in categories:
            continue
        
        # 随机生成边界框（归一化坐标）
        x_center = random.uniform(0.1, 0.9)
        y_center = random.uniform(0.1, 0.9)
        width = random.uniform(0.05, 0.3)
        height = random.uniform(0.05, 0.3)
        
        # 随机置信度
        confidence = random.uniform(confidence_threshold, 0.95)
        
        detections.append({
            "class_id": class_id,
            "class_name": class_name,
            "confidence": round(confidence, 3),
            "bbox": {
                "x_center": round(x_center, 4),
                "y_center": round(y_center, 4),
                "width": round(width, 4),
                "height": round(height, 4)
            },
            "color": CLASS_COLORS[class_id]
        })
    
    return {
        "detections": detections,
        "total_detections": len(detections),
        "processing_time": round(random.uniform(0.1, 0.5), 3),
        "fps": round(random.uniform(20, 40), 1),
        "model_used": "simulated"
    }


def draw_detections_on_image(image_data, detections):
    """在图片上绘制检测框（动态字体，避免标签重叠）"""
    try:
        # 打开图片
        image = Image.open(io.BytesIO(image_data)).convert("RGB")
        draw = ImageDraw.Draw(image)
        img_width, img_height = image.size

        # 按图片尺寸动态调整字体与线宽，避免小图上标签过大
        font_size = max(11, int(min(img_width, img_height) * 0.035))
        line_width = max(2, int(min(img_width, img_height) * 0.008))
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()

        placed_labels = []  # 已放置标签矩形，避免相互重叠

        # 绘制检测框
        for det in detections:
            bbox = det.get('bbox', {})
            x_center = bbox.get('x_center', 0)
            y_center = bbox.get('y_center', 0)
            width = bbox.get('width', 0)
            height = bbox.get('height', 0)
            color = det.get('color', '#3b82f6')
            class_name = det.get('class_name', 'Unknown')
            confidence = det.get('confidence', 0)

            # 计算边界框坐标
            x1 = int((x_center - width / 2) * img_width)
            y1 = int((y_center - height / 2) * img_height)
            x2 = int((x_center + width / 2) * img_width)
            y2 = int((y_center + height / 2) * img_height)

            # 绘制边界框
            draw.rectangle([x1, y1, x2, y2], outline=color, width=line_width)

            # 标签文字与尺寸
            label = f"{class_name} {confidence * 100:.0f}%"
            tb = draw.textbbox((0, 0), label, font=font)
            tw, th = tb[2] - tb[0], tb[3] - tb[1]

            # 默认放在框上方，超出顶部则放在框内
            lx = max(0, min(x1, img_width - tw - 6))
            ly = y1 - th - 6
            if ly < 0:
                ly = y1 + 2
            rect = (lx, ly, lx + tw + 6, ly + th + 4)

            # 若与已放置标签重叠，则向下偏移
            for _ in range(8):
                overlap = any(
                    not (rect[2] <= r[0] or rect[0] >= r[2] or rect[3] <= r[1] or rect[1] >= r[3])
                    for r in placed_labels
                )
                if not overlap or rect[3] + th + 4 > img_height:
                    break
                ly += th + 4
                rect = (lx, ly, lx + tw + 6, ly + th + 4)

            placed_labels.append(rect)

            # 绘制标签背景与文字
            draw.rectangle(rect, fill=color)
            draw.text((lx + 3, ly + 1), label, fill='white', font=font)

        # 保存到字节流
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='JPEG', quality=90)
        img_byte_arr.seek(0)

        return img_byte_arr.read()

    except Exception as e:
        print(f"[错误] 绘制检测框失败：{e}")
        return image_data


def save_detected_image(image_data, detections, original_filename=None, model_name=None):
    """保存检测过的图片，并将记录写入 SQLite 数据库"""
    try:
        # 生成唯一文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]

        if original_filename:
            # 保留原文件名（去掉扩展名）
            name = Path(original_filename).stem
        else:
            name = "image"

        filename = f"{name}_{timestamp}_{unique_id}.jpg"
        filepath = DETECTED_DIR / filename

        # 绘制检测框并保存
        annotated_image = draw_detections_on_image(image_data, detections)

        with open(filepath, 'wb') as f:
            f.write(annotated_image)

        # 写入数据库记录
        try:
            database.add_record(
                filename=filename,
                original_name=original_filename,
                detections=detections,
                model_name=model_name,
                image_size=len(annotated_image),
            )
        except Exception as db_err:
            print(f"[警告] 写入数据库记录失败：{db_err}")

        print(f"[成功] 保存检测图片：{filename}")

        return filename

    except Exception as e:
        print(f"[错误] 保存图片失败：{e}")
        return None


def perform_real_detection(image_data, confidence_threshold=0.5, iou_threshold=0.45, categories=None):
    """使用 YOLOv8 进行真实检测"""
    global model
    
    if model is None:
        model = load_model()
    
    if model is None:
        return simulate_detection(image_data, confidence_threshold, iou_threshold, categories)
    
    try:
        # 打开图片
        image = Image.open(io.BytesIO(image_data)).convert("RGB")
        
        # 运行检测
        # 注意：直接传 PIL Image，避免 numpy 数组被按 BGR 解析导致颜色错乱、漏检
        results = model.predict(
            source=image,
            conf=confidence_threshold,
            iou=iou_threshold,
            verbose=False
        )
        
        detections = []
        processing_time = 0
        
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # 获取边界框坐标（xyxy 格式）
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                
                # 转换为 YOLO 格式（xywh 归一化）
                img_width, img_height = image.size
                x_center = ((x1 + x2) / 2) / img_width
                y_center = ((y1 + y2) / 2) / img_height
                width = (x2 - x1) / img_width
                height = (y2 - y1) / img_height
                
                raw_cls = int(box.cls[0].cpu().numpy())
                confidence = float(box.conf[0].cpu().numpy())
                raw_name = model.names.get(raw_cls, "")

                if len(model.names) == 8:
                    # 微调后的 8 类道路检测模型：类别 ID 直接可用
                    class_id = raw_cls
                    coco_name = CLASS_NAMES.get(class_id, raw_name)
                else:
                    # COCO 80 类预训练模型：映射到项目的 8 个 KITTI 类别
                    coco_name = raw_name
                    class_id = COCO_TO_KITTI.get(coco_name)
                    if class_id is None:
                        # 不属于道路目标类别，直接忽略
                        continue

                class_name = CLASS_NAMES.get(class_id, raw_name)

                # 如果指定了类别过滤
                if categories and class_name not in categories:
                    continue

                # 过滤行车记录仪自车引擎盖误检：位于画面底部且横跨大部分宽度
                if width > 0.85 and y_center > 0.65:
                    continue

                detections.append({
                    "class_id": class_id,
                    "class_name": class_name,
                    "coco_class": coco_name,
                    "confidence": round(confidence, 3),
                    "bbox": {
                        "x_center": round(float(x_center), 4),
                        "y_center": round(float(y_center), 4),
                        "width": round(float(width), 4),
                        "height": round(float(height), 4)
                    },
                    "color": CLASS_COLORS.get(class_id, "#6b7280")
                })
            
            processing_time = result.speed.get('preprocess', 0) + result.speed.get('inference', 0) + result.speed.get('postprocess', 0)
        
        return {
            "detections": detections,
            "total_detections": len(detections),
            "processing_time": round(processing_time, 3),
            # processing_time 单位为毫秒，换算 FPS
            "fps": round(1000 / processing_time, 1) if processing_time > 0 else 0,
            "model_used": MODEL_TYPE or "yolov8",
            "model_name": MODEL_NAME or "yolov8"
        }
        
    except Exception as e:
        print(f"[错误] 检测失败：{e}")
        return simulate_detection(image_data, confidence_threshold, iou_threshold, categories)


@app.route('/')
def serve_frontend():
    """提供前端页面"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": MODEL_LOADED,
        "model_name": MODEL_NAME,
        "model_type": MODEL_TYPE,
        "yolo_available": YOLO_AVAILABLE,
        "class_names": CLASS_NAMES,
        "accuracy": MODEL_METRICS.get("mAP50"),
        "precision": MODEL_METRICS.get("precision"),
        "recall": MODEL_METRICS.get("recall"),
        "metrics": MODEL_METRICS
    })


@app.route('/api/detect', methods=['POST'])
def detect():
    """
    图片检测接口
    
    请求格式:
    - multipart/form-data: 图片文件 + 参数
    - 或 JSON: {"image": "base64编码的图片数据", "confidence": 0.5, "iou": 0.45, "categories": ["Car", "Pedestrian"]}
    """
    start_time = time.time()
    
    try:
        # 获取参数
        confidence_threshold = 0.5
        iou_threshold = 0.45
        categories = None
        
        # 处理 multipart/form-data（文件上传）
        if 'image' in request.files:
            image_file = request.files['image']
            image_data = image_file.read()
            
            # 从表单获取参数
            if 'confidence' in request.form:
                confidence_threshold = float(request.form['confidence'])
            if 'iou' in request.form:
                iou_threshold = float(request.form['iou'])
            if 'categories' in request.form:
                categories = request.form.getlist('categories')
        
        # 处理 JSON 请求
        elif request.is_json:
            data = request.get_json()
            
            if 'image' in data:
                # base64 编码的图片
                image_base64 = data['image']
                if ',' in image_base64:
                    # 移除 data:image/...;base64, 前缀
                    image_base64 = image_base64.split(',')[1]
                image_data = base64.b64decode(image_base64)
                
                confidence_threshold = data.get('confidence', 0.5)
                iou_threshold = data.get('iou', 0.45)
                categories = data.get('categories')
            else:
                return jsonify({"error": "缺少 image 字段"}), 400
        
        else:
            return jsonify({"error": "请上传图片文件或使用 JSON 格式"}), 400
        
        # 执行检测
        result = perform_real_detection(
            image_data,
            confidence_threshold=confidence_threshold,
            iou_threshold=iou_threshold,
            categories=categories
        )
        
        # 保存检测过的图片（同时写入数据库）
        original_filename = None
        if 'image' in request.files:
            original_filename = request.files['image'].filename

        saved_filename = save_detected_image(
            image_data,
            result.get('detections', []),
            original_filename,
            model_name=result.get('model_name'),
        )
        
        # 添加请求时间戳
        result['timestamp'] = datetime.now().isoformat()
        result['request_time_ms'] = round((time.time() - start_time) * 1000, 2)
        result['saved_image'] = saved_filename
        
        return jsonify(result)
        
    except Exception as e:
        app.logger.error(f"检测请求处理失败：{e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/detect/batch', methods=['POST'])
def detect_batch():
    """批量图片检测接口"""
    start_time = time.time()
    
    try:
        images = request.files.getlist('images')
        
        if not images:
            return jsonify({"error": "请上传图片文件"}), 400
        
        # 获取参数
        confidence_threshold = float(request.form.get('confidence', 0.5))
        iou_threshold = float(request.form.get('iou', 0.45))
        categories = request.form.getlist('categories')
        
        results = []
        total_detections = 0
        
        for image_file in images:
            image_data = image_file.read()
            result = perform_real_detection(
                image_data,
                confidence_threshold=confidence_threshold,
                iou_threshold=iou_threshold,
                categories=categories
            )
            results.append(result)
            total_detections += result['total_detections']
        
        return jsonify({
            "results": results,
            "total_images": len(results),
            "total_detections": total_detections,
            "average_processing_time": round(sum(r['processing_time'] for r in results) / len(results), 3),
            "timestamp": datetime.now().isoformat(),
            "request_time_ms": round((time.time() - start_time) * 1000, 2)
        })
        
    except Exception as e:
        app.logger.error(f"批量检测请求处理失败：{e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取系统统计信息（含数据库统计）"""
    db_stats = {}
    try:
        db_stats = database.get_stats()
    except Exception as e:
        print(f"[警告] 读取数据库统计失败：{e}")

    return jsonify({
        "total_samples": 150,
        "num_classes": 8,
        "class_names": CLASS_NAMES,
        "model_status": "loaded" if MODEL_LOADED else "not_loaded",
        "model_name": MODEL_NAME,
        "model_type": MODEL_TYPE,
        "accuracy": MODEL_METRICS.get("mAP50"),
        "metrics": MODEL_METRICS,
        "yolo_available": YOLO_AVAILABLE,
        "db": db_stats,
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/classes', methods=['GET'])
def get_classes():
    """获取所有检测类别"""
    return jsonify({
        "classes": CLASS_NAMES,
        "colors": CLASS_COLORS
    })


@app.route('/api/detected_images', methods=['GET'])
def get_detected_images():
    """获取已检测的图片列表（从 SQLite 数据库读取）"""
    try:
        limit = int(request.args.get('limit', 200))
        offset = int(request.args.get('offset', 0))

        data = database.list_records(limit=limit, offset=offset)

        # 检查文件是否仍存在（数据库与磁盘一致性）
        images = []
        for rec in data["records"]:
            filepath = DETECTED_DIR / rec["filename"]
            images.append({
                "id": rec["id"],
                "filename": rec["filename"],
                "original_name": rec["original_name"],
                "total_detections": rec["total_detections"],
                "class_counts": rec["class_counts"],
                "max_confidence": rec["max_confidence"],
                "model_name": rec["model_name"],
                "size": filepath.stat().st_size if filepath.exists() else rec["image_size"],
                "file_exists": filepath.exists(),
                "created": rec["created_at"],
            })

        return jsonify({
            "images": images,
            "total": data["total"],
            "limit": limit,
            "offset": offset,
            "source": "database",
            "directory": str(DETECTED_DIR)
        })

    except Exception as e:
        app.logger.error(f"获取图片列表失败：{e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/detected_images/<filename>', methods=['GET'])
def get_detected_image(filename):
    """获取指定的已检测图片"""
    try:
        filepath = DETECTED_DIR / filename
        if not filepath.exists():
            return jsonify({"error": "图片不存在"}), 404
        
        return send_from_directory(DETECTED_DIR, filename)
        
    except Exception as e:
        app.logger.error(f"获取图片失败：{e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/detected_images/<filename>', methods=['DELETE'])
def delete_detected_image(filename):
    """删除指定的已检测图片（同时删除数据库记录）"""
    try:
        # 安全校验：只允许删除 detected_images 目录下的文件名
        if "/" in filename or "\\" in filename or ".." in filename:
            return jsonify({"error": "非法的文件名"}), 400

        filepath = DETECTED_DIR / filename
        if not filepath.exists():
            return jsonify({"error": "图片不存在"}), 404

        filepath.unlink()
        database.delete_record(filename)

        return jsonify({
            "success": True,
            "message": f"图片 {filename} 已删除（含数据库记录）"
        })

    except Exception as e:
        app.logger.error(f"删除图片失败：{e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/detected_images', methods=['DELETE'])
def clear_detected_images():
    """清空全部已检测图片（文件 + 数据库记录）"""
    try:
        count = 0
        for filepath in DETECTED_DIR.glob("*.jpg"):
            filepath.unlink()
            count += 1
        database.clear_all_records()

        return jsonify({
            "success": True,
            "message": f"已清空 {count} 张图片及全部数据库记录"
        })

    except Exception as e:
        app.logger.error(f"清空图片失败：{e}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    # 默认使用 5050 端口（5000 常被其他项目占用），可通过环境变量 PORT 覆盖
    port = int(os.environ.get("PORT", 5050))

    print("=" * 60)
    print("无人驾驶目标检测系统 - 后端 API 服务")
    print("=" * 60)
    print(f"YOLOv8 可用：{YOLO_AVAILABLE}")
    print(f"前端目录：{app.static_folder}")
    print("=" * 60)
    
    # 尝试加载模型
    load_model()
    
    # 启动服务
    print("\n启动 Flask 服务...")
    print(f"访问地址：http://localhost:{port}")
    print(f"API 健康检查：http://localhost:{port}/api/health")
    print("=" * 60)
    
    # 使用 127.0.0.1 而不是 0.0.0.0，避免 Windows 防火墙问题
    app.run(host='127.0.0.1', port=port, debug=False, threaded=True)