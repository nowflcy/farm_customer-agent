"""
农产品智能客服系统 - 主程序
多Agent协作：客服Agent、分析Agent、纠错Agent、更新Agent
"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from agents import CustomerServiceAgent, AnalyzerAgent, CorrectorAgent, UpdaterAgent
from data import generate_dialogue_dataset, analyze_frequent_questions, save_dialogue_data
from knowledge_base import WIKI_DATA, get_product_info
from utils.helpers import format_timestamp, generate_session_id

class FarmCustomerServiceSystem:
    """农产品智能客服系统"""
    
    def __init__(self):
        print("🌾 正在初始化农产品智能客服系统...")
        
        # 初始化各Agent
        self.cs_agent = CustomerServiceAgent()
        self.analyzer_agent = AnalyzerAgent()
        self.corrector_agent = CorrectorAgent()
        self.updater_agent = UpdaterAgent()
        
        # 对话历史
        self.dialogues = []
        self.session_id = generate_session_id()
        
        print("✅ 系统初始化完成！")
        print(f"📊 知识库包含 {len(WIKI_DATA)} 种农产品")
    
    def chat(self, query: str, user_id: str = "anonymous") -> dict:
        """
        处理用户咨询（多Agent协作流程）
        
        流程：
        1. 客服Agent生成回答
        2. 纠错Agent检查回答
        3. 如需要，更新Agent优化知识库
        """
        print(f"\n{'='*60}")
        print(f"📝 用户问题: {query}")
        print(f"{'='*60}")
        
        # Step 1: 客服Agent生成回答
        print("\n🤖 [客服Agent] 正在生成回答...")
        cs_result = self.cs_agent.process({
            "query": query,
            "user_id": user_id,
            "session_id": self.session_id
        })
        
        answer = cs_result["answer"]
        print(f"💬 初步回答: {answer}")
        
        # Step 2: 纠错Agent检查
        print("\n🔍 [纠错Agent] 正在检查回答准确性...")
        correction_result = self.corrector_agent.process({
            "query": query,
            "answer": answer,
            "product": cs_result.get("product"),
            "category": cs_result.get("category")
        })
        
        if correction_result["is_correct"]:
            print("✅ 回答检查通过")
            final_answer = answer
        else:
            print(f"⚠️ 发现 {len(correction_result['corrections'])} 处需要修正:")
            for i, err in enumerate(correction_result["corrections"], 1):
                print(f"   {i}. {err}")
            final_answer = correction_result["corrected_answer"]
            print(f"📝 修正后回答: {final_answer}")
        
        # Step 3: 如有纠错，触发更新Agent
        if not correction_result["is_correct"]:
            print("\n🔄 [更新Agent] 正在生成知识库更新建议...")
            update_result = self.updater_agent.process({
                "correction_result": correction_result,
                "action": "suggest_update"
            })
            
            if update_result["suggestions"]:
                print("📋 知识库更新建议:")
                for sug in update_result["suggestions"]:
                    print(f"   • {sug}")
        
        # 记录对话
        dialogue = {
            "id": f"D{len(self.dialogues)+1:04d}",
            "session_id": self.session_id,
            "timestamp": format_timestamp(),
            "user": query,
            "agent": final_answer,
            "product": cs_result.get("product"),
            "category": cs_result.get("category"),
            "confidence": cs_result.get("confidence"),
            "corrected": not correction_result["is_correct"]
        }
        self.dialogues.append(dialogue)
        
        return {
            "answer": final_answer,
            "product": cs_result.get("product"),
            "category": cs_result.get("category"),
            "confidence": cs_result.get("confidence"),
            "corrected": not correction_result["is_correct"],
            "session_id": self.session_id
        }
    
    def analyze_dialogues(self) -> dict:
        """分析所有对话，提取高频问题"""
        print(f"\n{'='*60}")
        print("📊 [分析Agent] 正在分析对话数据...")
        print(f"{'='*60}")
        
        if not self.dialogues:
            print("⚠️ 暂无对话数据")
            return {}
        
        result = self.analyzer_agent.process({
            "dialogues": self.dialogues,
            "analysis_type": "frequent_questions"
        })
        
        print(f"\n📈 分析结果:")
        print(f"   总对话数: {result['total_analyzed']}")
        
        print(f"\n📌 高频问题Top 5:")
        for i, q in enumerate(result['frequent_questions'][:5], 1):
            print(f"   {i}. {q['pattern']} ({q['count']}次)")
        
        print(f"\n📊 问题分类分布:")
        for cat, count in result['category_distribution'].items():
            pct = count / result['total_analyzed'] * 100
            print(f"   • {cat}: {count}次 ({pct:.1f}%)")
        
        print(f"\n🌾 农产品咨询分布:")
        for prod, count in result['product_distribution'].items():
            pct = count / result['total_analyzed'] * 100
            print(f"   • {prod}: {count}次 ({pct:.1f}%)")
        
        print(f"\n💡 业务洞察:")
        for insight in result['insights']:
            print(f"   • {insight}")
        
        return result
    
    def get_stats(self) -> dict:
        """获取系统统计信息"""
        return {
            "total_dialogues": len(self.dialogues),
            "session_id": self.session_id,
            "agents": {
                "客服Agent": self.cs_agent.get_status(),
                "分析Agent": self.analyzer_agent.get_status(),
                "纠错Agent": self.corrector_agent.get_status(),
                "更新Agent": self.updater_agent.get_status()
            },
            "knowledge_base": {
                "products": list(WIKI_DATA.keys()),
                "total_entries": sum(len(v) for v in WIKI_DATA.values())
            }
        }
    
    def save_data(self, filepath: str = None):
        """保存对话数据"""
        if filepath is None:
            filepath = Path(__file__).parent / "data" / "dialogues.json"
        
        save_dialogue_data(self.dialogues, filepath)
        print(f"\n💾 对话数据已保存到: {filepath}")
        return filepath


def demo():
    """系统演示"""
    print("\n" + "="*70)
    print("🌾 农产品智能客服系统 - MVP演示")
    print("   多Agent协作：客服 → 纠错 → 更新")
    print("="*70)
    
    # 初始化系统
    system = FarmCustomerServiceSystem()
    
    # 模拟用户咨询
    test_queries = [
        "红薯怎么储存？",
        "西瓜现在多少钱一斤？",
        "玉米有什么营养价值？",
        "小麦什么时候播种？",
        "红薯生虫了怎么办？",
        "怎么挑选好的西瓜？",
    ]
    
    print("\n" + "-"*70)
    print("💬 开始模拟用户咨询...")
    print("-"*70)
    
    for query in test_queries:
        result = system.chat(query)
        print(f"\n✅ 最终回答: {result['answer'][:100]}...")
    
    # 分析对话数据
    system.analyze_dialogues()
    
    # 保存数据
    system.save_data()
    
    # 显示统计
    print(f"\n{'='*70}")
    print("📊 系统统计")
    print(f"{'='*70}")
    stats = system.get_stats()
    print(f"总对话数: {stats['total_dialogues']}")
    print(f"知识库产品: {', '.join(stats['knowledge_base']['products'])}")
    print(f"知识库条目: {stats['knowledge_base']['total_entries']}")
    
    print("\n" + "="*70)
    print("✅ 演示完成！")
    print("="*70)
    
    return system


def interactive_mode():
    """交互模式"""
    system = FarmCustomerServiceSystem()
    
    print("\n🌾 农产品智能客服系统已启动")
    print("支持的农产品: 红薯、西瓜、玉米、小麦")
    print("输入 'quit' 退出，输入 'analyze' 分析对话数据\n")
    
    while True:
        query = input("👤 您: ").strip()
        
        if query.lower() == 'quit':
            print("👋 再见！")
            break
        
        if query.lower() == 'analyze':
            system.analyze_dialogues()
            continue
        
        if not query:
            continue
        
        result = system.chat(query)
        print(f"🤖 客服: {result['answer']}\n")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='农产品智能客服系统')
    parser.add_argument('--mode', choices=['demo', 'interactive'], 
                       default='demo', help='运行模式')
    parser.add_argument('--generate-data', action='store_true',
                       help='生成模拟对话数据')
    
    args = parser.parse_args()
    
    if args.generate_data:
        print("正在生成模拟对话数据...")
        dialogues = generate_dialogue_dataset(500)
        filepath = save_dialogue_data(dialogues)
        stats = analyze_frequent_questions(dialogues)
        print(f"\n已生成 {len(dialogues)} 条对话数据")
        print(f"保存路径: {filepath}")
        print(f"\n高频问题统计:")
        for cat, count in stats['category_stats'].items():
            print(f"  {cat}: {count}条")
    elif args.mode == 'interactive':
        interactive_mode()
    else:
        demo()
