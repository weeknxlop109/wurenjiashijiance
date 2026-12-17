"""
SQLite 图片数据库模块 - 无人驾驶目标检测系统
用于持久化存储检测过的图片记录（文件名、类别统计、置信度、时间等）

数据库文件：detected_images.db（与 app.py 同目录）
图片文件仍存放在 detected_images/ 目录，数据库只存元数据。
"""
import json
import sqlite3
import threading
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "detected_images.db"

# 线程锁：Flask threaded=True 时多线程写数据库需要加锁
_db_lock = threading.Lock()


def get_connection():
    """获取数据库连接（启用 WAL 模式提升并发读写性能）"""
    conn = sqlite3.connect(str(DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """初始化数据库表结构（幂等，可重复调用）"""
    with _db_lock:
        conn = get_connection()
        try:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS detected_images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL UNIQUE,      -- detected_images/ 下的文件名
                    original_name TEXT,                  -- 用户上传的原始文件名
                    total_detections INTEGER DEFAULT 0,  -- 检测到的目标总数
                    classes_json TEXT DEFAULT '[]',      -- 各类别计数（JSON 对象）
                    max_confidence REAL DEFAULT 0,       -- 最高置信度
                    model_name TEXT,                     -- 使用的模型
                    image_size INTEGER DEFAULT 0,        -- 文件大小（字节）
                    created_at TEXT NOT NULL             -- 入库时间（ISO 格式）
                );
                CREATE INDEX IF NOT EXISTS idx_detected_created
                    ON detected_images(created_at DESC);
            """)
            conn.commit()
        finally:
            conn.close()
    print(f"[数据库] 已初始化：{DB_PATH}")


def add_record(filename, original_name=None, detections=None, model_name=None,
               image_size=0):
    """插入一条检测记录，返回记录 id；文件名重复时忽略"""
    detections = detections or []

    # 统计各类别数量与最高置信度
    class_counts = {}
    max_conf = 0.0
    for det in detections:
        name = det.get("class_name", "Unknown")
        class_counts[name] = class_counts.get(name, 0) + 1
        conf = float(det.get("confidence", 0))
        if conf > max_conf:
            max_conf = conf

    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO detected_images
                (filename, original_name, total_detections, classes_json,
                 max_confidence, model_name, image_size, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    filename,
                    original_name,
                    len(detections),
                    json.dumps(class_counts, ensure_ascii=False),
                    round(max_conf, 4),
                    model_name,
                    image_size,
                    datetime.now().isoformat(),
                ),
            )
            conn.commit()
            return cursor.lastrowid if cursor.rowcount else None
        finally:
            conn.close()


def list_records(limit=200, offset=0):
    """分页查询检测记录（按时间倒序，最新在前）"""
    with _db_lock:
        conn = get_connection()
        try:
            rows = conn.execute(
                """
                SELECT * FROM detected_images
                ORDER BY datetime(created_at) DESC, id DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()
            total = conn.execute("SELECT COUNT(*) FROM detected_images").fetchone()[0]
        finally:
            conn.close()

    records = []
    for row in rows:
        item = dict(row)
        try:
            item["class_counts"] = json.loads(item.pop("classes_json") or "{}")
        except Exception:
            item["class_counts"] = {}
        records.append(item)

    return {"records": records, "total": total, "limit": limit, "offset": offset}


def get_record_by_filename(filename):
    """按文件名查询单条记录"""
    with _db_lock:
        conn = get_connection()
        try:
            row = conn.execute(
                "SELECT * FROM detected_images WHERE filename = ?", (filename,)
            ).fetchone()
        finally:
            conn.close()
    if row is None:
        return None
    item = dict(row)
    try:
        item["class_counts"] = json.loads(item.pop("classes_json") or "{}")
    except Exception:
        item["class_counts"] = {}
    return item


def delete_record(filename):
    """删除一条记录，返回是否删除成功"""
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.execute(
                "DELETE FROM detected_images WHERE filename = ?", (filename,)
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()


def clear_all_records():
    """清空所有记录，返回删除的记录数"""
    with _db_lock:
        conn = get_connection()
        try:
            total = conn.execute("SELECT COUNT(*) FROM detected_images").fetchone()[0]
            conn.execute("DELETE FROM detected_images")
            conn.commit()
            return total
        finally:
            conn.close()


def get_stats():
    """数据库汇总统计：记录总数、目标总数、类别分布"""
    with _db_lock:
        conn = get_connection()
        try:
            total_rows = conn.execute(
                "SELECT COUNT(*) AS n, COALESCE(SUM(total_detections), 0) AS d, "
                "COALESCE(SUM(image_size), 0) AS s FROM detected_images"
            ).fetchone()
            rows = conn.execute("SELECT classes_json FROM detected_images").fetchall()
        finally:
            conn.close()

    class_totals = {}
    for row in rows:
        counts = None
        try:
            counts = json.loads(row["classes_json"] or "{}")
        except Exception:
            counts = None
        # 兼容历史脏数据：classes_json 可能是列表而非对象
        if isinstance(counts, dict):
            for name, cnt in counts.items():
                class_totals[name] = class_totals.get(name, 0) + int(cnt)

    return {
        "db_total_images": total_rows["n"],
        "db_total_detections": total_rows["d"],
        "db_total_size": total_rows["s"],
        "class_totals": class_totals,
    }


def sync_files_from_disk(directory):
    """
    一次性迁移：把 detected_images/ 目录中已存在但没有入库记录的图片
    补录到数据库（用于数据库建立之前的历史图片）。
    """
    directory = Path(directory)
    if not directory.exists():
        return 0

    with _db_lock:
        conn = get_connection()
        try:
            existing = {
                r["filename"]
                for r in conn.execute("SELECT filename FROM detected_images").fetchall()
            }
            added = 0
            for filepath in directory.glob("*.jpg"):
                if filepath.name in existing:
                    continue
                stat = filepath.stat()
                conn.execute(
                    """
                    INSERT OR IGNORE INTO detected_images
                    (filename, original_name, total_detections, classes_json,
                     max_confidence, model_name, image_size, created_at)
                    VALUES (?, ?, 0, '[]', 0, 'migrated', ?, ?)
                    """,
                    (
                        filepath.name,
                        filepath.name,
                        stat.st_size,
                        datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    ),
                )
                added += 1
            conn.commit()
            if added:
                print(f"[数据库] 已迁移 {added} 张历史图片记录到数据库")
            return added
        finally:
            conn.close()


# 模块加载即建表
init_db()