"""
辅助工具函数
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

def format_timestamp(dt: datetime = None) -> str:
    """格式化时间戳"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def save_json(data: Any, filepath: Path, indent: int = 2):
    """保存JSON文件"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)

def load_json(filepath: Path) -> Any:
    """加载JSON文件"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def truncate_text(text: str, max_length: int = 100) -> str:
    """截断文本"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."

def calculate_similarity(text1: str, text2: str) -> float:
    """简单文本相似度计算（Jaccard）"""
    set1 = set(text1)
    set2 = set(text2)
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    return intersection / union if union > 0 else 0

def categorize_question(question: str) -> str:
    """简单问题分类"""
    keywords = {
        "种植": "种植技术",
        "播种": "种植技术",
        "土壤": "种植技术",
        "施肥": "种植技术",
        "虫": "病虫害防治",
        "病": "病虫害防治",
        "储存": "储存方法",
        "保存": "储存方法",
        "营养": "营养价值",
        "好处": "营养价值",
        "热量": "营养价值",
        "选": "选购技巧",
        "挑": "选购技巧",
        "买": "选购技巧",
        "价格": "价格行情",
        "钱": "价格行情",
        "物流": "物流配送",
        "快递": "物流配送",
    }
    
    for keyword, category in keywords.items():
        if keyword in question:
            return category
    
    return "其他"

def generate_session_id() -> str:
    """生成会话ID"""
    return datetime.now().strftime("%Y%m%d%H%M%S") + str(hash(datetime.now()))[-6:]
