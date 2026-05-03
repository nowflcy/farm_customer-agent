"""
基础Agent类
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
import json
from datetime import datetime

class BaseAgent(ABC):
    """Agent基类"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.memory = []
        self.logs = []
    
    def log(self, action: str, details: Dict[str, Any]):
        """记录日志"""
        self.logs.append({
            "timestamp": datetime.now().isoformat(),
            "agent": self.name,
            "action": action,
            "details": details
        })
    
    def remember(self, info: Dict[str, Any]):
        """记忆信息"""
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            **info
        })
        # 限制记忆长度
        if len(self.memory) > 100:
            self.memory = self.memory[-100:]
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理输入，子类必须实现"""
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """获取Agent状态"""
        return {
            "name": self.name,
            "description": self.description,
            "memory_size": len(self.memory),
            "log_count": len(self.logs)
        }
