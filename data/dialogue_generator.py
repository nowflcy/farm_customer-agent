"""
客服对话数据生成器 - 模拟真实客服对话
"""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

# 对话模板
DIALOGUE_TEMPLATES = {
    "种植技术": [
        ("请问{product}什么时候种比较好？", "{product}的种植时间：{answer}"),
        ("{product}怎么种才能高产？", "{product}高产种植要点：{answer}"),
        ("种{product}需要什么土壤？", "{product}对土壤的要求：{answer}"),
        ("{product}一亩地种多少棵？", "{product}种植密度：{answer}"),
    ],
    "病虫害": [
        ("我的{product}长虫了怎么办？", "{product}常见虫害及防治：{answer}"),
        ("{product}叶子发黄是什么病？", "{product}常见病害：{answer}"),
        ("怎么预防{product}病虫害？", "{product}病虫害预防：{answer}"),
        ("{product}有黑斑正常吗？", "{product}黑斑问题：{answer}"),
    ],
    "储存": [
        ("{product}怎么保存时间长？", "{product}储存方法：{answer}"),
        ("{product}可以放多久？", "{product}储存期限：{answer}"),
        ("{product}需要放冰箱吗？", "{product}储存温度：{answer}"),
        ("{product}发芽了还能吃吗？", "关于{product}发芽：{answer}"),
    ],
    "营养": [
        ("{product}有什么营养价值？", "{product}的营养成分：{answer}"),
        ("吃{product}有什么好处？", "{product}的功效：{answer}"),
        ("{product}热量高吗？", "{product}的热量：{answer}"),
        ("{product}适合减肥吃吗？", "{product}与减肥：{answer}"),
    ],
    "选购": [
        ("怎么挑选好的{product}？", "{product}选购技巧：{answer}"),
        ("{product}什么样的好吃？", "{product}品质判断：{answer}"),
        ("买{product}要注意什么？", "选购{product}的注意事项：{answer}"),
    ],
    "价格": [
        ("{product}现在多少钱一斤？", "{product}当前价格：{answer}"),
        ("{product}什么时候买便宜？", "{product}价格走势：{answer}"),
        ("你们{product}怎么卖？", "{product}售价：{answer}"),
    ],
    "物流": [
        ("{product}能快递吗？", "{product}物流配送：{answer}"),
        ("{product}运输会坏吗？", "{product}运输保障：{answer}"),
        ("多久能收到货？", "配送时效：{answer}"),
    ],
    "其他": [
        ("{product}产地是哪里？", "{product}产地：{answer}"),
        ("你们{product}是有机的吗？", "{product}种植方式：{answer}"),
        ("{product}可以退货吗？", "售后服务：{answer}"),
    ]
}

# 答案库
ANSWER_BANK = {
    "红薯": {
        "种植时间": "春薯3-4月播种，秋薯6-7月播种，气温稳定在15℃以上即可",
        "高产要点": "选择沙壤土，合理密植每亩3000-4000株，施足基肥，注意排水",
        "土壤要求": "疏松、肥沃、排水良好的沙壤土，pH值5.5-6.5最佳",
        "种植密度": "一般每亩3000-4000株，行距60-80cm，株距25-30cm",
        "虫害防治": "常见甘薯天蛾、斜纹夜蛾，可用生物农药或物理防治",
        "病害防治": "常见黑斑病、根腐病，选用抗病品种，轮作防治",
        "储存方法": "地窖储存温度10-15℃，湿度85-90%，可存4-6个月",
        "储存期限": "地窖4-6个月，常温1-2个月",
        "储存温度": "适宜温度10-15℃，避免低温冻害",
        "发芽问题": "红薯发芽后仍可食用，但营养会下降，建议去除芽眼",
        "营养成分": "富含淀粉、膳食纤维、维生素A、维生素C、钾、铁",
        "功效": "促进消化、增强免疫力、抗氧化、辅助控糖",
        "热量": "每100g约86千卡",
        "减肥": "红薯膳食纤维丰富，饱腹感强，适合减肥期间食用",
        "选购技巧": "表皮光滑无破损，手感坚实，无软烂发芽",
        "品质判断": "秋季收获的红薯最甜，形状规整、大小适中为佳",
        "当前价格": "市场价1.5-3.5元/斤，平均2.5元/斤",
        "价格走势": "秋季低价，春季高价",
        "产地": "主产区包括河南、山东、四川、安徽等地",
        "种植方式": "采用传统种植方式，部分产品为有机种植",
    },
    "西瓜": {
        "种植时间": "露地3-4月播种，设施栽培可提前至1-2月",
        "高产要点": "选择沙质壤土，双蔓或三蔓整枝，每株留1-2个瓜，保证钾肥供应",
        "土壤要求": "土层深厚、排水良好的沙质壤土，pH值6.0-7.0",
        "种植密度": "每亩600-800株，根据品种调整",
        "虫害防治": "常见蚜虫、红蜘蛛、瓜绢螟，注意防治传毒媒介",
        "病害防治": "常见枯萎病、炭疽病，轮作是预防枯萎病的关键",
        "储存方法": "完整西瓜阴凉处存放，切开的需冷藏",
        "储存期限": "完整瓜7-10天，切开的建议2天内食用",
        "储存温度": "适宜温度10-15℃，避免冻害",
        "营养成分": "水分92%以上，含番茄红素、维生素C、瓜氨酸、钾",
        "功效": "清热解暑、利尿消肿、抗氧化、保护心血管",
        "热量": "每100g约30千卡，是低热量水果",
        "减肥": "西瓜热量低水分高，适合减肥期间适量食用",
        "选购技巧": "纹路清晰、底斑发黄、瓜蒂弯曲、声音清脆",
        "品质判断": "轻拍发出清脆'咚咚'声，同等大小选重者",
        "当前价格": "市场价1-4元/斤，平均2元/斤",
        "价格走势": "夏季低价，冬季高价",
        "物流配送": "可以快递，采用防震包装，保证新鲜送达",
        "运输保障": "专业包装，损坏包赔",
        "产地": "主产区包括新疆、宁夏、山东、河南等地",
    },
    "玉米": {
        "种植时间": "春玉米4-5月，夏玉米6月，秋玉米7-8月",
        "高产要点": "大喇叭口期保证肥水供应，紧凑型品种每亩4000-5000株",
        "土壤要求": "适应性强，土层深厚、肥力中上的壤土为佳",
        "种植密度": "紧凑型4000-5000株/亩，平展型3000-3500株/亩",
        "虫害防治": "常见玉米螟、粘虫、蚜虫，可用生物防治",
        "病害防治": "常见大斑病、小斑病、锈病，选用抗病品种",
        "储存方法": "籽粒水分降至13%以下，低温干燥储存",
        "储存期限": "鲜食玉米冷藏3-5天，冷冻6-12个月",
        "营养成分": "富含碳水化合物、蛋白质、膳食纤维、维生素B族、叶黄素",
        "功效": "促进肠道健康、保护视力、提供持久能量",
        "热量": "鲜玉米每100g约86千卡",
        "减肥": "玉米膳食纤维丰富，是健康的粗粮选择",
        "选购技巧": "苞叶翠绿、花丝新鲜、籽粒饱满有光泽",
        "品质判断": "乳熟期采摘的最佳，甜糯适口",
        "当前价格": "市场价1.2-3元/斤，平均1.8元/斤",
        "价格走势": "秋季收获期价格较低",
        "产地": "主产区包括黑龙江、吉林、河南、山东等地",
    },
    "小麦": {
        "种植时间": "冬小麦9-10月，春小麦3-4月",
        "高产要点": "返青期、拔节期、孕穗期三个关键施肥期",
        "土壤要求": "土层深厚、结构良好的壤土，pH值6.0-7.5",
        "种植密度": "冬小麦每亩10-15公斤播种量",
        "虫害防治": "常见蚜虫、麦蜘蛛、吸浆虫，注意一喷三防",
        "病害防治": "常见条锈病、赤霉病、白粉病，选用抗病品种",
        "储存方法": "籽粒水分降至12.5%以下，低温干燥储存",
        "储存期限": "适宜条件下可储存2-3年",
        "营养成分": "富含淀粉、蛋白质（面筋）、B族维生素、矿物质",
        "功效": "提供能量、维持神经系统健康、促进消化",
        "热量": "面粉每100g约364千卡",
        "选购技巧": "面粉色泽自然、无异味、粉质细腻",
        "品质判断": "麦粒饱满、无霉变、无虫蛀、发芽率高",
        "当前价格": "市场价1.3-1.6元/斤，平均1.45元/斤",
        "价格走势": "国家保护价收购，价格稳定",
        "产地": "主产区包括河南、山东、河北、安徽等地",
    }
}

def generate_dialogue(product, category, template_idx=None):
    """生成单条对话"""
    templates = DIALOGUE_TEMPLATES.get(category, DIALOGUE_TEMPLATES["其他"])
    if template_idx is None:
        template_idx = random.randint(0, len(templates) - 1)
    
    user_template, agent_template = templates[template_idx % len(templates)]
    
    # 获取答案
    answers = ANSWER_BANK.get(product, {})
    answer_key = random.choice(list(answers.keys())) if answers else "请咨询客服"
    answer = answers.get(answer_key, "请咨询客服")
    
    user_msg = user_template.format(product=product)
    agent_msg = agent_template.format(product=product, answer=answer)
    
    return {
        "product": product,
        "category": category,
        "user": user_msg,
        "agent": agent_msg,
        "timestamp": datetime.now().isoformat()
    }

def generate_dialogue_dataset(num_samples=500):
    """生成对话数据集"""
    products = ["红薯", "西瓜", "玉米", "小麦"]
    categories = list(DIALOGUE_TEMPLATES.keys())
    
    dialogues = []
    for i in range(num_samples):
        product = random.choice(products)
        category = random.choice(categories)
        dialogue = generate_dialogue(product, category)
        dialogue["id"] = f"D{i+1:04d}"
        dialogue["timestamp"] = (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat()
        dialogues.append(dialogue)
    
    return dialogues

def analyze_frequent_questions(dialogues, top_n=20):
    """分析高频问题"""
    from collections import Counter
    
    # 统计各类问题数量
    category_count = Counter([d["category"] for d in dialogues])
    product_count = Counter([d["product"] for d in dialogues])
    
    # 统计关键词
    keywords = []
    for d in dialogues:
        text = d["user"] + " " + d["agent"]
        keywords.extend([w for w in ["种植", "价格", "储存", "营养", "病虫害", "怎么", "什么"] if w in text])
    keyword_count = Counter(keywords)
    
    return {
        "category_stats": dict(category_count.most_common()),
        "product_stats": dict(product_count.most_common()),
        "keyword_stats": dict(keyword_count.most_common(top_n)),
        "total_dialogues": len(dialogues)
    }

def save_dialogue_data(dialogues, filepath=None):
    """保存对话数据"""
    if filepath is None:
        filepath = Path(__file__).parent / "dialogues.json"
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(dialogues, f, ensure_ascii=False, indent=2)
    
    return filepath

def load_dialogue_data(filepath=None):
    """加载对话数据"""
    if filepath is None:
        filepath = Path(__file__).parent / "dialogues.json"
    
    if not filepath.exists():
        return []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

if __name__ == "__main__":
    # 生成数据
    print("正在生成客服对话数据...")
    dialogues = generate_dialogue_dataset(500)
    
    # 保存数据
    filepath = save_dialogue_data(dialogues)
    print(f"已保存 {len(dialogues)} 条对话到 {filepath}")
    
    # 分析高频问题
    stats = analyze_frequent_questions(dialogues)
    print("\n=== 高频问题分析 ===")
    print(f"总对话数: {stats['total_dialogues']}")
    print("\n问题分类统计:")
    for cat, count in stats['category_stats'].items():
        print(f"  {cat}: {count}条 ({count/len(dialogues)*100:.1f}%)")
    print("\n农产品咨询统计:")
    for prod, count in stats['product_stats'].items():
        print(f"  {prod}: {count}条 ({count/len(dialogues)*100:.1f}%)")
