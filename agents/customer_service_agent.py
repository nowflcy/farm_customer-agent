"""
客服Agent - 处理客户咨询
"""
from typing import Dict, Any, List
import re
from .base_agent import BaseAgent
from knowledge_base import search_knowledge, get_product_info, get_price_info

class CustomerServiceAgent(BaseAgent):
    """客服Agent - 回答客户关于农产品的咨询"""
    
    def __init__(self):
        super().__init__(
            name="客服Agent",
            description="处理客户咨询，提供农产品相关信息"
        )
        self.products = ["红薯", "西瓜", "玉米", "小麦"]
        self.categories = {
            "种植": "种植技术",
            "播种": "种植技术",
            "土壤": "种植技术",
            "施肥": "种植技术",
            "虫": "病虫害防治",
            "病": "病虫害防治",
            "储存": "储存方法",
            "保存": "储存方法",
            "放": "储存方法",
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
            "运输": "物流配送"
        }
    
    def _extract_product(self, query: str) -> str:
        """从查询中提取农产品名称"""
        for product in self.products:
            if product in query:
                return product
        return None
    
    def _extract_category(self, query: str) -> str:
        """从查询中提取问题类别"""
        for keyword, category in self.categories.items():
            if keyword in query:
                return category
        return None
    
    def _generate_answer(self, product: str, category: str, query: str) -> str:
        """生成回答"""
        info = get_product_info(product)
        if not info:
            return f"抱歉，暂时没有{product}的相关信息。"
        
        # 根据类别获取信息
        if category == "价格行情":
            price = get_price_info(product)
            if price:
                return f"{product}当前市场价格为{price['avg']}{price['unit']}（范围：{price['min']}-{price['max']}{price['unit']}）。{price['season']}。"
        
        # 从知识库搜索
        results = search_knowledge(query, product)
        if results:
            content = results[0]["content"]
            if isinstance(content, dict):
                content = list(content.values())[0]
            return f"关于{product}的问题：{content}"
        
        # 返回概述
        return f"关于{product}：{info['概述']}"
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理客户咨询
        
        Args:
            input_data: {
                "query": "用户问题",
                "user_id": "用户ID（可选）",
                "session_id": "会话ID（可选）"
            }
        
        Returns:
            {
                "answer": "回答内容",
                "product": "识别的农产品",
                "category": "问题类别",
                "confidence": "置信度",
                "need_correction": "是否需要纠错"
            }
        """
        query = input_data.get("query", "")
        
        # 提取信息
        product = self._extract_product(query)
        category = self._extract_category(query)
        
        # 记录
        self.remember({
            "type": "query",
            "query": query,
            "product": product,
            "category": category
        })
        
        # 生成回答
        if not product:
            answer = "您好！请问您想了解红薯、西瓜、玉米还是小麦的相关信息呢？"
            confidence = 0.3
        else:
            answer = self._generate_answer(product, category, query)
            confidence = 0.8 if category else 0.6
        
        result = {
            "answer": answer,
            "product": product,
            "category": category,
            "confidence": confidence,
            "need_correction": confidence < 0.7,
            "query": query
        }
        
        self.log("answer_generated", result)
        return result
