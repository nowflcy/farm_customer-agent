"""
Web服务 - FastAPI接口
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from main import FarmCustomerServiceSystem
from data import generate_dialogue_dataset, save_dialogue_data, analyze_frequent_questions

app = FastAPI(title="农产品智能客服系统", version="1.0.0")

# 全局系统实例
system = FarmCustomerServiceSystem()

# 数据模型
class ChatRequest(BaseModel):
    query: str
    user_id: Optional[str] = "anonymous"

class ChatResponse(BaseModel):
    answer: str
    product: Optional[str]
    category: Optional[str]
    confidence: float
    corrected: bool
    session_id: str

class AnalysisResult(BaseModel):
    frequent_questions: List[dict]
    category_distribution: dict
    product_distribution: dict
    insights: List[str]
    total_analyzed: int

# HTML界面
HTML_CONTENT = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>农产品智能客服系统</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 { font-size: 28px; margin-bottom: 10px; }
        .header p { opacity: 0.9; }
        .chat-container {
            height: 400px;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
        }
        .message {
            margin-bottom: 15px;
            display: flex;
            align-items: flex-start;
        }
        .message.user { justify-content: flex-end; }
        .message-content {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 18px;
            font-size: 14px;
            line-height: 1.5;
        }
        .message.user .message-content {
            background: #667eea;
            color: white;
            border-bottom-right-radius: 4px;
        }
        .message.bot .message-content {
            background: white;
            color: #333;
            border-bottom-left-radius: 4px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .avatar {
            width: 36px;
            height: 36px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 18px;
            margin: 0 10px;
        }
        .input-area {
            padding: 20px;
            background: white;
            border-top: 1px solid #e9ecef;
            display: flex;
            gap: 10px;
        }
        .input-area input {
            flex: 1;
            padding: 12px 16px;
            border: 2px solid #e9ecef;
            border-radius: 25px;
            font-size: 14px;
            outline: none;
        }
        .input-area input:focus { border-color: #667eea; }
        .input-area button {
            padding: 12px 24px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
        }
        .input-area button:hover { background: #5a6fd6; }
        .quick-questions {
            padding: 15px 20px;
            background: white;
            border-top: 1px solid #e9ecef;
        }
        .quick-questions h3 {
            font-size: 14px;
            color: #666;
            margin-bottom: 10px;
        }
        .quick-btn {
            display: inline-block;
            padding: 6px 12px;
            margin: 4px;
            background: #f0f0f0;
            border: none;
            border-radius: 15px;
            font-size: 12px;
            cursor: pointer;
        }
        .quick-btn:hover { background: #e0e0e0; }
        .stats {
            padding: 20px;
            background: white;
            border-top: 1px solid #e9ecef;
        }
        .stats h3 { margin-bottom: 15px; color: #333; }
        .stat-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
        }
        .stat-item {
            text-align: center;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 10px;
        }
        .stat-value {
            font-size: 24px;
            font-weight: bold;
            color: #667eea;
        }
        .stat-label {
            font-size: 12px;
            color: #666;
            margin-top: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌾 农产品智能客服</h1>
            <p>多Agent协作：客服 → 纠错 → 更新</p>
        </div>
        
        <div class="chat-container" id="chatContainer">
            <div class="message bot">
                <div class="avatar">🤖</div>
                <div class="message-content">
                    您好！我是农产品智能客服助手。我可以为您解答关于红薯、西瓜、玉米、小麦的问题。<br><br>
                    您可以问我：种植技术、病虫害防治、储存方法、营养价值、选购技巧、价格行情等。
                </div>
            </div>
        </div>
        
        <div class="quick-questions">
            <h3>🔥 热门问题</h3>
            <button class="quick-btn" onclick="sendQuick('红薯怎么储存？')">红薯储存</button>
            <button class="quick-btn" onclick="sendQuick('西瓜多少钱一斤？')">西瓜价格</button>
            <button class="quick-btn" onclick="sendQuick('玉米怎么种？')">玉米种植</button>
            <button class="quick-btn" onclick="sendQuick('小麦什么时候播种？')">小麦播种</button>
            <button class="quick-btn" onclick="sendQuick('红薯有什么营养？')">红薯营养</button>
        </div>
        
        <div class="input-area">
            <input type="text" id="userInput" placeholder="请输入您的问题..." onkeypress="handleKeyPress(event)">
            <button onclick="sendMessage()">发送</button>
        </div>
        
        <div class="stats">
            <h3>📊 系统状态</h3>
            <div class="stat-grid">
                <div class="stat-item">
                    <div class="stat-value" id="dialogueCount">0</div>
                    <div class="stat-label">对话数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">4</div>
                    <div class="stat-label">农产品</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">4</div>
                    <div class="stat-label">Agent</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">8</div>
                    <div class="stat-label">问题分类</div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let dialogueCount = 0;
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') sendMessage();
        }
        
        function sendQuick(text) {
            document.getElementById('userInput').value = text;
            sendMessage();
        }
        
        async function sendMessage() {
            const input = document.getElementById('userInput');
            const query = input.value.trim();
            if (!query) return;
            
            // 添加用户消息
            addMessage(query, 'user');
            input.value = '';
            
            // 显示加载中
            const loadingId = addMessage('思考中...', 'bot', true);
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({query: query})
                });
                const data = await response.json();
                
                // 移除加载消息
                document.getElementById(loadingId).remove();
                
                // 添加机器人回复
                let answer = data.answer;
                if (data.corrected) {
                    answer += ' <span style="color:#999;font-size:12px;">[已纠错]</span>';
                }
                addMessage(answer, 'bot');
                
                // 更新统计
                dialogueCount++;
                document.getElementById('dialogueCount').textContent = dialogueCount;
                
            } catch (error) {
                document.getElementById(loadingId).remove();
                addMessage('抱歉，系统出现错误，请稍后重试。', 'bot');
            }
        }
        
        function addMessage(text, sender, isLoading = false) {
            const container = document.getElementById('chatContainer');
            const id = 'msg_' + Date.now();
            const avatar = sender === 'user' ? '👤' : '🤖';
            const html = `
                <div class="message ${sender}" id="${id}">
                    ${sender === 'bot' ? `<div class="avatar">${avatar}</div>` : ''}
                    <div class="message-content">${text}</div>
                    ${sender === 'user' ? `<div class="avatar">${avatar}</div>` : ''}
                </div>
            `;
            container.insertAdjacentHTML('beforeend', html);
            container.scrollTop = container.scrollHeight;
            return id;
        }
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_CONTENT

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """客服对话接口"""
    try:
        result = system.chat(request.query, request.user_id)
        return ChatResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analyze")
async def analyze():
    """分析对话数据"""
    try:
        result = system.analyze_dialogues()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def stats():
    """获取系统统计"""
    return system.get_stats()

@app.post("/generate-data")
async def generate_data(count: int = 500):
    """生成模拟对话数据"""
    try:
        dialogues = generate_dialogue_dataset(count)
        filepath = save_dialogue_data(dialogues)
        stats = analyze_frequent_questions(dialogues)
        return {
            "message": f"已生成 {count} 条对话数据",
            "filepath": str(filepath),
            "stats": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
