"""
更新Agent - 根据纠错结果更新知识库
"""
from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path
import json
from .base_agent import BaseAgent
from knowledge_base import WIKI_DATA

class UpdaterAgent(BaseAgent):
    """更新Agent - 根据反馈更新知识库"""
    
    def __init__(self):
        super().__init__(
            name="更新Agent",
            description="根据纠错结果更新知识库"
        )
        self.pending_updates = []
        self.update_history = []
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理知识库更新
        
        Args:
            input_data: {
                "correction_result": "纠错结果",
                "action": "auto_update|suggest_update|batch_update",
                "updates": [{"product": "", "category": "", "content": ""}]
            }
        
        Returns:
            {
                "updated": "是否更新成功",
                "updates_made": [{"field": "", "old_value": "", "new_value": ""}],
                "suggestions": ["建议1", "建议2"],
                "kb_version": "知识库版本"
            }
        """
        action = input_data.get("action", "suggest_update")
        correction = input_data.get("correction_result", {})
        manual_updates = input_data.get("updates", [])
        
        updates_made = []
        suggestions = []
        
        if action == "auto_update" and correction:
            # 自动根据纠错结果更新
            if not correction.get("is_correct", True):
                auto_updates = self._generate_updates_from_correction(correction)
                for update in auto_updates:
                    success = self._apply_update(update)
                    if success:
                        updates_made.append(update)
        
        elif action == "batch_update" and manual_updates:
            # 批量手动更新
            for update in manual_updates:
                success = self._apply_update(update)
                if success:
                    updates_made.append(update)
        
        else:
            # 生成更新建议
            suggestions = self._generate_update_suggestions(correction)
        
        # 记录更新历史
        if updates_made:
            self.update_history.append({
                "timestamp": datetime.now().isoformat(),
                "updates": updates_made,
                "action": action
            })
        
        result = {
            "updated": len(updates_made) > 0,
            "updates_made": updates_made,
            "suggestions": suggestions,
            "kb_version": self._get_kb_version(),
            "pending_count": len(self.pending_updates)
        }
        
        self.log("kb_update", {"count": len(updates_made), "action": action})
        return result
    
    def _generate_updates_from_correction(self, correction: Dict) -> List[Dict]:
        """从纠错结果生成更新"""
        updates = []
        
        corrections = correction.get("corrections", [])
        query = correction.get("query", "")
        corrected_answer = correction.get("corrected_answer", "")
        
        # 提取产品
        product = None
        for p in ["红薯", "西瓜", "玉米", "小麦"]:
            if p in query:
                product = p
                break
        
        if not product:
            return updates
        
        # 根据错误类型生成更新
        for error in corrections:
            if "储存" in error:
                updates.append({
                    "product": product,
                    "field": "储存方法",
                    "old_value": "",
                    "new_value": corrected_answer,
                    "reason": "补充储存信息"
                })
            elif "营养" in error:
                updates.append({
                    "product": product,
                    "field": "营养价值",
                    "old_value": "",
                    "new_value": corrected_answer,
                    "reason": "补充营养信息"
                })
        
        return updates
    
    def _apply_update(self, update: Dict) -> bool:
        """应用更新到知识库"""
        try:
            product = update.get("product")
            field = update.get("field")
            new_value = update.get("new_value")
            
            if product in WIKI_DATA and field in WIKI_DATA[product]:
                # 记录旧值
                old_value = WIKI_DATA[product][field]
                update["old_value"] = old_value
                
                # 更新值
                WIKI_DATA[product][field] = new_value
                
                # 保存到文件
                self._save_kb()
                return True
            
            return False
        except Exception as e:
            self.log("update_error", {"error": str(e), "update": update})
            return False
    
    def _generate_update_suggestions(self, correction: Dict) -> List[str]:
        """生成更新建议"""
        suggestions = []
        
        if not correction:
            return suggestions
        
        corrections = correction.get("corrections", [])
        query = correction.get("query", "")
        
        for error in corrections:
            if "储存" in error:
                suggestions.append(f"建议补充'{query}'相关的储存方法知识")
            elif "营养" in error:
                suggestions.append(f"建议补充'{query}'相关的营养价值知识")
            elif "价格" in error:
                suggestions.append(f"建议更新价格信息，确保数据准确性")
        
        return suggestions
    
    def _save_kb(self):
        """保存知识库到文件"""
        kb_file = Path(__file__).parent.parent / "knowledge_base" / "wiki_data.json"
        with open(kb_file, 'w', encoding='utf-8') as f:
            json.dump(WIKI_DATA, f, ensure_ascii=False, indent=2)
    
    def _get_kb_version(self) -> str:
        """获取知识库版本"""
        return f"v1.0.{len(self.update_history)}"
    
    def add_pending_update(self, update: Dict):
        """添加待处理更新"""
        self.pending_updates.append({
            "timestamp": datetime.now().isoformat(),
            **update
        })
    
    def get_pending_updates(self) -> List[Dict]:
        """获取待处理更新"""
        return self.pending_updates
    
    def approve_pending_updates(self, indices: List[int]) -> Dict:
        """审批待处理更新"""
        approved = []
        rejected = []
        
        for i in sorted(indices, reverse=True):
            if 0 <= i < len(self.pending_updates):
                update = self.pending_updates.pop(i)
                success = self._apply_update(update)
                if success:
                    approved.append(update)
                else:
                    rejected.append(update)
        
        return {
            "approved": len(approved),
            "rejected": len(rejected),
            "remaining": len(self.pending_updates)
        }
