"""
纠错Agent - 检测回答错误并纠正
"""
from typing import Dict, Any, List
from .base_agent import BaseAgent
from knowledge_base import get_product_info, get_price_info

class CorrectorAgent(BaseAgent):
    """纠错Agent - 检查客服回答的准确性"""
    
    def __init__(self):
        super().__init__(
            name="纠错Agent",
            description="检测回答错误并纠正"
        )
        self.correction_history = []
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        检查并纠正回答
        
        Args:
            input_data: {
                "query": "用户问题",
                "answer": "原回答",
                "product": "农产品",
                "category": "问题类别"
            }
        
        Returns:
            {
                "is_correct": "是否正确",
                "confidence": "置信度",
                "corrections": ["错误1", "错误2"],
                "corrected_answer": "纠正后的回答",
                "suggestions": ["建议1", "建议2"]
            }
        """
        query = input_data.get("query", "")
        answer = input_data.get("answer", "")
        product = input_data.get("product")
        category = input_data.get("category")
        
        corrections = []
        suggestions = []
        
        # 1. 检查产品信息准确性
        if product:
            product_errors = self._check_product_info(product, category, answer)
            corrections.extend(product_errors)
        
        # 2. 检查价格信息
        price_errors = self._check_price_info(product, answer)
        corrections.extend(price_errors)
        
        # 3. 检查回答完整性
        completeness = self._check_completeness(query, answer)
        if completeness:
            suggestions.extend(completeness)
        
        # 4. 生成纠正后的回答
        corrected_answer = answer
        if corrections:
            corrected_answer = self._generate_correction(answer, corrections, product, category)
        
        is_correct = len(corrections) == 0
        
        result = {
            "is_correct": is_correct,
            "confidence": 0.9 if is_correct else 0.5,
            "corrections": corrections,
            "corrected_answer": corrected_answer if not is_correct else answer,
            "suggestions": suggestions,
            "original_answer": answer
        }
        
        # 记录纠错历史
        if not is_correct:
            self.correction_history.append({
                "query": query,
                "original": answer,
                "corrected": corrected_answer,
                "corrections": corrections
            })
        
        self.log("correction_check", {"is_correct": is_correct, "correction_count": len(corrections)})
        return result
    
    def _check_product_info(self, product: str, category: str, answer: str) -> List[str]:
        """检查产品信息准确性"""
        errors = []
        info = get_product_info(product)
        
        if not info:
            errors.append(f"知识库中未找到{product}的详细信息")
            return errors
        
        # 检查是否包含关键信息
        if category == "储存方法" and "储存" not in answer and "保存" not in answer:
            errors.append("回答未包含储存相关信息")
        
        if category == "营养价值" and "营养" not in answer and "含有" not in answer:
            errors.append("回答未包含营养相关信息")
        
        return errors
    
    def _check_price_info(self, product: str, answer: str) -> List[str]:
        """检查价格信息"""
        errors = []
        
        if product and ("价格" in answer or "元" in answer):
            price_info = get_price_info(product)
            if price_info:
                # 检查价格范围是否合理
                import re
                prices = re.findall(r'(\d+\.?\d*)', answer)
                for p in prices:
                    try:
                        p_val = float(p)
                        if p_val < price_info["min"] * 0.5 or p_val > price_info["max"] * 2:
                            errors.append(f"价格{p_val}可能超出正常范围")
                    except:
                        pass
        
        return errors
    
    def _check_completeness(self, query: str, answer: str) -> List[str]:
        """检查回答完整性"""
        suggestions = []
        
        if len(answer) < 20:
            suggestions.append("回答过于简短，建议补充更多细节")
        
        if "请咨询" in answer or "抱歉" in answer:
            suggestions.append("回答不够确定，建议完善知识库")
        
        return suggestions
    
    def _generate_correction(self, answer: str, corrections: List[str], product: str, category: str) -> str:
        """生成纠正后的回答"""
        # 简单策略：从知识库重新获取信息
        info = get_product_info(product)
        if info and category:
            cat_key = category.replace("防治", "").replace("方法", "").replace("价值", "")
            for key in info.keys():
                if cat_key in key:
                    content = info[key]
                    if isinstance(content, dict):
                        return f"关于{product}的{category}：" + "；".join([f"{k}：{v}" for k, v in content.items()])
                    return f"关于{product}的{category}：{content}"
        
        return answer + "\n\n【已修正】"
    
    def get_correction_stats(self) -> Dict[str, Any]:
        """获取纠错统计"""
        return {
            "total_corrections": len(self.correction_history),
            "common_errors": self._analyze_common_errors()
        }
    
    def _analyze_common_errors(self) -> Dict[str, int]:
        """分析常见错误类型"""
        from collections import Counter
        error_types = []
        for h in self.correction_history:
            for c in h.get("corrections", []):
                if "储存" in c:
                    error_types.append("储存信息缺失")
                elif "营养" in c:
                    error_types.append("营养信息缺失")
                elif "价格" in c:
                    error_types.append("价格信息错误")
                else:
                    error_types.append("其他")
        return dict(Counter(error_types))
