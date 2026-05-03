"""
分析Agent - 分析对话数据，提取高频问题
"""
from typing import Dict, Any, List
from collections import Counter
from .base_agent import BaseAgent

class AnalyzerAgent(BaseAgent):
    """分析Agent - 分析客服对话，识别高频问题"""
    
    def __init__(self):
        super().__init__(
            name="分析Agent",
            description="分析对话数据，提取高频问题"
        )
        self.frequent_patterns = {}
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析对话数据
        
        Args:
            input_data: {
                "dialogues": [对话列表],
                "analysis_type": "frequent_questions|trends|sentiment"
            }
        
        Returns:
            {
                "frequent_questions": [{"question": "", "count": 0, "category": ""}],
                "category_distribution": {"类别": 数量},
                "product_distribution": {"产品": 数量},
                "insights": ["洞察1", "洞察2"]
            }
        """
        dialogues = input_data.get("dialogues", [])
        analysis_type = input_data.get("analysis_type", "frequent_questions")
        
        if not dialogues:
            return {"error": "没有对话数据可供分析"}
        
        # 统计类别分布
        category_dist = Counter([d.get("category", "其他") for d in dialogues])
        
        # 统计产品分布
        product_dist = Counter([d.get("product", "未知") for d in dialogues])
        
        # 提取高频问题
        question_patterns = {}
        for d in dialogues:
            user_q = d.get("user", "")
            # 简化问题作为模式
            pattern = self._simplify_question(user_q)
            if pattern not in question_patterns:
                question_patterns[pattern] = {
                    "pattern": pattern,
                    "examples": [],
                    "count": 0,
                    "category": d.get("category", "其他"),
                    "product": d.get("product", "未知")
                }
            question_patterns[pattern]["count"] += 1
            if len(question_patterns[pattern]["examples"]) < 3:
                question_patterns[pattern]["examples"].append(user_q)
        
        # 排序获取高频问题
        frequent = sorted(
            question_patterns.values(),
            key=lambda x: x["count"],
            reverse=True
        )[:20]
        
        # 生成洞察
        insights = self._generate_insights(category_dist, product_dist, frequent)
        
        result = {
            "frequent_questions": frequent,
            "category_distribution": dict(category_dist),
            "product_distribution": dict(product_dist),
            "insights": insights,
            "total_analyzed": len(dialogues)
        }
        
        self.log("analysis_complete", {"type": analysis_type, "count": len(dialogues)})
        return result
    
    def _simplify_question(self, question: str) -> str:
        """简化问题提取模式"""
        # 移除具体产品名
        products = ["红薯", "西瓜", "玉米", "小麦"]
        pattern = question
        for p in products:
            pattern = pattern.replace(p, "{产品}")
        return pattern
    
    def _generate_insights(self, category_dist, product_dist, frequent) -> List[str]:
        """生成业务洞察"""
        insights = []
        
        # 最热门类别
        top_category = category_dist.most_common(1)[0]
        insights.append(f"用户最关注'{top_category[0]}'类问题，占比{top_category[1]/sum(category_dist.values())*100:.1f}%")
        
        # 最热门产品
        top_product = product_dist.most_common(1)[0]
        insights.append(f"'{top_product[0]}'是咨询量最大的农产品")
        
        # 高频问题建议
        if frequent:
            top_q = frequent[0]
            insights.append(f"建议针对'{top_q['pattern']}'类问题优化知识库内容")
        
        # 知识库缺口
        low_cats = [cat for cat, count in category_dist.items() if count < 10]
        if low_cats:
            insights.append(f"'{', '.join(low_cats)}'类问题较少，可能需要加强相关内容")
        
        return insights
