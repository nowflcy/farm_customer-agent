"""
农产品智能客服系统 - MVP配置
"""
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
KB_DIR = BASE_DIR / "knowledge_base"

DATA_DIR.mkdir(exist_ok=True)
KB_DIR.mkdir(exist_ok=True)

# 农产品列表
PRODUCTS = ["红薯", "西瓜", "玉米", "小麦"]

# 问题分类
CATEGORIES = ["种植技术", "病虫害", "价格", "储存", "营养", "选购", "物流", "其他"]

# 服务配置
HOST = "0.0.0.0"
PORT = 8000
