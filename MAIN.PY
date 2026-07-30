import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(title="ms_bij_1607 Chatbot")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = None

def generate_local_response(user_msg: str) -> str:
    msg_lower = user_msg.lower().strip()
    
    if any(word in msg_lower for word in ["hi", "hello", "hey", "greetings"]):
        return "Hello! I am **ms_bij_1607**, your AI assistant. How can I help you today?"
    
    if "who are you" in msg_lower or "your name" in msg_lower:
        return "I am **ms_bij_1607**, a friendly and smart AI chatbot!"
    
    if "how are you" in msg_lower:
        return "I'm doing great, thank you for asking! How can I assist you today?"
    
    if "python" in msg_lower or "scrape" in msg_lower or "script" in msg_lower:
        return (
            "Here is a simple example in Python using `requests` and `BeautifulSoup`:\n\n"
            "```python\n"
            "import requests\n"
            "from bs4 import BeautifulSoup\n\n"
            "url = 'https://example.com'\n"
            "response = requests.get(url)\n"
            "soup = BeautifulSoup(response.text, 'html.parser')\n"
            "print(soup.title.text)\n"
            "```"
        )
    
    if "quantum" in msg_lower or "explain" in msg_lower:
        return (
            "**Quantum Computing Explained Simply:**\n\n"
            "Classical computers process information using bits (0 or 1).\n"
            "Quantum computers use **qubits**, which can exist in multiple states simultaneously (superposition).\n"
            "This allows them to solve complex calculations much faster than traditional computers!"
        )

    return (
        f"Thank you for your message: *\"{user_msg}\"*\n\n"
        "I am **ms_bij_1607**! Currently running in local assistant mode. "
        "To enable live OpenAI / OpenRouter responses, add a valid `OPENAI_API_KEY` to your `.env` file."
    )

def get_openai_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or api_key == "your_openai_api_key_here":
        return None
    if api_key.startswith("sk-or-v1"):
        return OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
    return OpenAI(api_key=api_key)

class ChatRequest(BaseModel):
    message: str
    history: list

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ms_bij_1607 - AI Chat</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

        :root {
            --bg-main: #ffffff;
            --bg-sidebar: #f8f9fa;
            --border-color: #e5e7eb;
            --text-primary: #111827;
            --text-secondary: #4b5563;
            --text-muted: #9ca3af;
            --primary-purple: #7c3aed;
            --purple-hover: #6d28d9;
            --purple-light: #f3e8ff;
            --avatar-user-bg: #8b5cf6;
            --font-main: 'Inter', sans-serif;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: var(--font-main);
            background-color: var(--bg-main);
            color: var(--text-primary);
            height: 100vh;
            display: flex;
            overflow: hidden;
        }

        .app-container {
            display: flex;
            width: 100vw;
            height: 100vh;
        }

        /* SIDEBAR */
        .sidebar {
            width: 260px;
            background-color: var(--bg-sidebar);
            border-right: 1px solid var(--border-color);
            display: flex;
            flex-direction: column;
            padding: 20px 16px;
            height: 100%;
            flex-shrink: 0;
            transition: all 0.3s ease;
        }

        .new-chat-btn {
            background-color: #ffffff;
            border: 1px solid var(--border-color);
            border-radius: 12px;
            color: var(--text-primary);
            font-family: var(--font-main);
            font-weight: 500;
            font-size: 0.9rem;
            padding: 12px 16px;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 10px;
            width: 100%;
            transition: all 0.2s ease;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
        }

        .new-chat-btn:hover {
            background-color: #f3f4f6;
            border-color: #d1d5db;
            transform: translateY(-1px);
        }

        .new-chat-btn svg { color: var(--primary-purple); }

        .recent-chats-sec {
            margin-top: 28px;
            flex: 1;
            display: flex;
            flex-direction: column;
            gap: 8px;
            overflow-y: auto;
        }

        .recent-title {
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            padding-left: 8px;
            margin-bottom: 8px;
        }

        .chat-item {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 10px 12px;
            border-radius: 8px;
            color: var(--text-primary);
            font-size: 0.88rem;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.2s;
        }

        .chat-item:hover, .chat-item.active { background-color: #eef2f6; }
        .chat-item svg { color: var(--text-secondary); flex-shrink: 0; }

        .sidebar-footer {
            border-top: 1px solid var(--border-color);
            padding-top: 16px;
            margin-top: auto;
        }

        .profile-badge {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 8px 6px;
        }

        .avatar-circle {
            width: 32px;
            height: 32px;
            border-radius: 50%;
            background-color: var(--avatar-user-bg);
            color: #ffffff;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.9rem;
        }

        .profile-name {
            font-size: 0.9rem;
            font-weight: 600;
            color: var(--text-primary);
        }

        /* MAIN PANEL */
        .main-panel {
            flex: 1;
            display: flex;
            flex-direction: column;
            height: 100%;
            background-color: var(--bg-main);
            position: relative;
        }

        .top-header {
            height: 60px;
            padding: 0 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            background-color: var(--bg-main);
            border-bottom: 1px solid rgba(229, 231, 235, 0.5);
            z-index: 10;
        }

        .header-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: var(--text-primary);
        }

        .pro-selector-wrapper { position: relative; }

        .pro-selector {
            appearance: none;
            -webkit-appearance: none;
            background-color: var(--bg-main);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 8px 32px 8px 16px;
            font-family: var(--font-main);
            font-size: 0.88rem;
            font-weight: 500;
            color: var(--text-primary);
            cursor: pointer;
            transition: all 0.2s;
        }

        .pro-selector:hover { background-color: #f9fafb; border-color: #d1d5db; }

        .pro-selector-wrapper::after {
            content: "";
            position: absolute;
            right: 14px;
            top: 50%;
            transform: translateY(-50%);
            width: 0;
            height: 0;
            border-left: 4px solid transparent;
            border-right: 4px solid transparent;
            border-top: 5px solid var(--text-secondary);
            pointer-events: none;
        }

        .chat-scroll-area {
            flex: 1;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
        }

        .welcome-landing {
            margin: auto;
            width: 90%;
            max-width: 680px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 40px 20px;
            text-align: center;
        }

        .logo-container {
            width: 64px;
            height: 64px;
            border-radius: 16px;
            background: linear-gradient(135deg, #ec4899 0%, #a855f7 100%);
            margin-bottom: 24px;
        }

        .welcome-landing h2 {
            font-size: 1.85rem;
            font-weight: 700;
            color: var(--text-primary);
            margin-bottom: 10px;
            letter-spacing: -0.5px;
        }

        .welcome-landing p {
            font-size: 0.95rem;
            color: var(--text-secondary);
            line-height: 1.5;
            margin-bottom: 36px;
            max-width: 500px;
        }

        .cards-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 16px;
            width: 100%;
        }

        .suggestion-card {
            background-color: var(--bg-main);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 20px;
            cursor: pointer;
            text-align: left;
            transition: all 0.2s ease-in-out;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .suggestion-card:hover {
            background-color: #f9fafb;
            border-color: #d1d5db;
            transform: translateY(-1px);
        }

        .card-icon { font-size: 1.25rem; margin-bottom: 4px; }
        .card-title { font-size: 0.92rem; font-weight: 600; color: var(--text-primary); }
        .card-desc { font-size: 0.8rem; color: var(--text-secondary); line-height: 1.4; }

        .messages-list {
            width: 100%;
            max-width: 720px;
            margin: 0 auto;
            padding: 30px 20px;
            display: flex;
            flex-direction: column;
            gap: 24px;
        }

        .msg-wrapper { display: flex; gap: 16px; width: 100%; }
        .msg-wrapper.user { justify-content: flex-end; }

        .msg-avatar {
            width: 32px;
            height: 32px;
            border-radius: 50%;
            overflow: hidden;
            flex-shrink: 0;
        }

        .msg-content-wrapper {
            max-width: 75%;
            display: flex;
            flex-direction: column;
            gap: 4px;
        }

        .msg-bubble {
            padding: 12px 18px;
            border-radius: 18px;
            font-size: 0.95rem;
            line-height: 1.5;
            word-break: break-word;
        }

        .msg-wrapper.user .msg-bubble {
            background-color: var(--purple-light);
            color: var(--text-primary);
            border-top-right-radius: 4px;
        }

        .msg-wrapper.assistant .msg-bubble {
            background-color: #f3f4f6;
            color: var(--text-primary);
            border-top-left-radius: 4px;
        }

        .msg-time { font-size: 0.75rem; color: var(--text-muted); margin-top: 2px; }
        .msg-wrapper.user .msg-time { align-self: flex-end; margin-right: 4px; }
        .msg-wrapper.assistant .msg-time { align-self: flex-start; margin-left: 4px; }

        .typing-dots {
            display: flex;
            align-items: center;
            gap: 5px;
            padding: 14px 20px;
            background-color: #f3f4f6;
            border-radius: 18px;
            border-top-left-radius: 4px;
            width: fit-content;
        }

        .dot {
            width: 6px;
            height: 6px;
            background-color: var(--text-secondary);
            border-radius: 50%;
            animation: bounce 1.4s infinite ease-in-out both;
        }

        .dot:nth-child(1) { animation-delay: -0.32s; }
        .dot:nth-child(2) { animation-delay: -0.16s; }

        @keyframes bounce {
            0%, 80%, 100% { transform: scale(0); opacity: 0.3; }
            40% { transform: scale(1); opacity: 1; }
        }

        .bottom-controls-area {
            padding: 20px 20px 16px 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
            background-color: var(--bg-main);
            z-index: 10;
        }

        .pill-input-wrapper {
            width: 100%;
            max-width: 680px;
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 8px 12px;
            display: flex;
            align-items: center;
            gap: 12px;
            background-color: var(--bg-main);
            transition: border-color 0.2s, box-shadow 0.2s;
        }

        .pill-input-wrapper:focus-within {
            border-color: var(--primary-purple);
            box-shadow: 0 0 0 1px var(--primary-purple);
        }

        .attachment-btn {
            background: none;
            border: none;
            color: var(--text-secondary);
            cursor: pointer;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 6px;
            border-radius: 50%;
            transition: background-color 0.2s;
        }

        .attachment-btn:hover { background-color: #f3f4f6; color: var(--text-primary); }

        .pill-textbox {
            flex: 1;
            border: none;
            outline: none;
            font-family: var(--font-main);
            font-size: 0.95rem;
            color: var(--text-primary);
            background: transparent;
            padding: 8px 4px;
        }

        .pill-textbox::placeholder { color: var(--text-muted); }

        .pill-send-btn {
            background-color: #e5e7eb;
            border: none;
            color: #ffffff;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            cursor: pointer;
            display: flex;
            justify-content: center;
            align-items: center;
            transition: background-color 0.2s, transform 0.1s;
            flex-shrink: 0;
        }

        .pill-send-btn.active { background-color: var(--primary-purple); }
        .pill-send-btn.active:hover { background-color: var(--purple-hover); transform: scale(1.04); }
        .pill-send-btn.active:active { transform: scale(0.96); }

        .disclaimer-text {
            font-size: 0.72rem;
            color: var(--text-secondary);
            margin-top: 10px;
            text-align: center;
            opacity: 0.85;
        }

        @media (max-width: 768px) {
            .sidebar { display: none; }
            .cards-grid { grid-template-columns: 1fr; }
            .top-header { padding: 0 16px; }
        }
    </style>
</head>
<body>
    <div class="app-container">
        <!-- SIDEBAR -->
        <aside class="sidebar">
            <button class="new-chat-btn" onclick="clearChat()">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="12" y1="5" x2="12" y2="19"></line>
                    <line x1="5" y1="12" x2="19" y2="12"></line>
                </svg>
                New Chat
            </button>

            <div class="recent-chats-sec">
                <div class="recent-title">Recent Chats</div>
                <div class="chat-item active" onclick="clearChat()">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                    </svg>
                    Welcome Chat
                </div>
            </div>

            <div class="sidebar-footer">
                <div class="profile-badge">
                    <div class="avatar-circle">M</div>
                    <span class="profile-name">ms_bij_1607</span>
                </div>
            </div>
        </aside>

        <!-- MAIN PANEL -->
        <main class="main-panel">
            <header class="top-header">
                <div class="header-title">ms_bij_1607</div>
                <div class="pro-selector-wrapper">
                    <select class="pro-selector">
                        <option value="pro">ms_bij_1607 Pro</option>
                        <option value="basic">ms_bij_1607 Basic</option>
                    </select>
                </div>
            </header>

            <div id="chatScrollArea" class="chat-scroll-area">
                <!-- Welcome Landing Screen -->
                <div id="welcomeLanding" class="welcome-landing">
                    <div class="logo-container"></div>
                    <h2>Hello, I'm ms_bij_1607</h2>
                    <p>How can I help you today? I can write code, analyze data, or help you brainstorm ideas.</p>
                    
                    <div class="cards-grid">
                        <div class="suggestion-card" onclick="sendSuggestion('Explain a complex topic like quantum computing in simple terms')">
                            <span class="card-icon">💡</span>
                            <div class="card-title">Explain a complex topic</div>
                            <div class="card-desc">like quantum computing in simple terms</div>
                        </div>
                        <div class="suggestion-card" onclick="sendSuggestion('Write a script to scrape a website in Python')">
                            <span class="card-icon" style="color: #7c3aed;">&lt;/&gt;</span>
                            <div class="card-title">Write a script</div>
                            <div class="card-desc">to scrape a website in Python</div>
                        </div>
                    </div>
                </div>

                <!-- Messages list -->
                <div id="messagesList" class="messages-list" style="display: none;"></div>
            </div>

            <!-- Input area -->
            <div class="bottom-controls-area">
                <div class="pill-input-wrapper">
                    <button class="attachment-btn" title="Attach file">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"></path>
                        </svg>
                    </button>
                    
                    <input type="text" id="chatInput" class="pill-textbox" placeholder="Message ms_bij_1607..." oninput="handleInputState()" onkeydown="handleKeyDown(event)">
                    
                    <button id="sendBtn" class="pill-send-btn" onclick="sendMessage()">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                            <line x1="12" y1="19" x2="12" y2="5"></line>
                            <polyline points="5 12 12 5 19 12"></polyline>
                        </svg>
                    </button>
                </div>
                <div class="disclaimer-text">
                    ms_bij_1607 can make mistakes. Consider checking important information.
                </div>
            </div>
        </main>
    </div>

    <script>
        const chatScrollArea = document.getElementById('chatScrollArea');
        const welcomeLanding = document.getElementById('welcomeLanding');
        const messagesList = document.getElementById('messagesList');
        const chatInput = document.getElementById('chatInput');
        const sendBtn = document.getElementById('sendBtn');

        let chatHistory = [];

        function handleInputState() {
            if (chatInput.value.trim().length > 0) {
                sendBtn.classList.add('active');
            } else {
                sendBtn.classList.remove('active');
            }
        }

        function appendMessage(sender, text) {
            if (welcomeLanding.style.display !== 'none') {
                welcomeLanding.style.display = 'none';
                messagesList.style.display = 'flex';
            }

            const wrapper = document.createElement('div');
            wrapper.classList.add('msg-wrapper', sender);

            if (sender === 'assistant') {
                const avatarDiv = document.createElement('div');
                avatarDiv.classList.add('msg-avatar');
                avatarDiv.innerHTML = '<div class="avatar-circle" style="background:#a855f7;width:32px;height:32px;font-size:0.8rem;">M</div>';
                wrapper.appendChild(avatarDiv);
            }

            const contentWrapper = document.createElement('div');
            contentWrapper.classList.add('msg-content-wrapper');

            const bubble = document.createElement('div');
            bubble.classList.add('msg-bubble');
            bubble.innerText = text;

            const timeDiv = document.createElement('div');
            timeDiv.classList.add('msg-time');
            const now = new Date();
            timeDiv.innerText = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

            contentWrapper.appendChild(bubble);
            contentWrapper.appendChild(timeDiv);
            wrapper.appendChild(contentWrapper);
            
            messagesList.appendChild(wrapper);
            chatScrollArea.scrollTop = chatScrollArea.scrollHeight;
        }

        let typingWrapper = null;
        function showTypingIndicator() {
            if (typingWrapper) return;

            typingWrapper = document.createElement('div');
            typingWrapper.classList.add('msg-wrapper', 'assistant');

            const avatarDiv = document.createElement('div');
            avatarDiv.classList.add('msg-avatar');
            avatarDiv.innerHTML = '<div class="avatar-circle" style="background:#a855f7;width:32px;height:32px;font-size:0.8rem;">M</div>';
            typingWrapper.appendChild(avatarDiv);

            const contentWrapper = document.createElement('div');
            contentWrapper.classList.add('msg-content-wrapper');

            const dots = document.createElement('div');
            dots.classList.add('typing-dots');
            for (let i = 0; i < 3; i++) {
                const dot = document.createElement('span');
                dot.classList.add('dot');
                dots.appendChild(dot);
            }

            contentWrapper.appendChild(dots);
            typingWrapper.appendChild(contentWrapper);
            messagesList.appendChild(typingWrapper);
            chatScrollArea.scrollTop = chatScrollArea.scrollHeight;
        }

        function removeTypingIndicator() {
            if (typingWrapper) {
                typingWrapper.remove();
                typingWrapper = null;
            }
        }

        async function sendMessage() {
            const text = chatInput.value.trim();
            if (!text) return;

            chatInput.value = '';
            handleInputState();

            appendMessage('user', text);
            showTypingIndicator();

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        message: text,
                        history: chatHistory
                    })
                });

                if (!response.ok) {
                    const errData = await response.json().catch(() => ({}));
                    throw new Error(errData.detail || `Server error: ${response.status}`);
                }

                const data = await response.json();
                
                removeTypingIndicator();
                appendMessage('assistant', data.reply);

                chatHistory.push({ role: 'user', content: text });
                chatHistory.push({ role: 'assistant', content: data.reply });

            } catch (error) {
                console.error("Communication error:", error);
                removeTypingIndicator();
                appendMessage('assistant', "Error: " + error.message);
            }
        }

        function handleKeyDown(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }

        function sendSuggestion(text) {
            chatInput.value = text;
            sendMessage();
        }

        function clearChat() {
            messagesList.innerHTML = '';
            messagesList.style.display = 'none';
            welcomeLanding.style.display = 'flex';
            chatHistory = [];
        }
    </script>
</body>
</html>
    """

@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    try:
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        openai_client = get_openai_client()

        if not openai_client:
            return {"reply": generate_local_response(req.message)}

        # System prompt (persona definition)
        messages = [{
            "role": "system",
            "content": (
                "You are ms_bij_1607, a helpful, concise, and friendly AI assistant. "
                "Always introduce yourself as ms_bij_1607 if asked, and maintain a warm, professional tone."
            )
        }]
        
        # Extend with conversation history
        if req.history:
            messages.extend(req.history)
        
        # Add current user message
        messages.append({"role": "user", "content": req.message})

        # Select appropriate model based on provider key format
        model_name = "openai/gpt-4o-mini" if api_key.startswith("sk-or-v1") else "gpt-4o"

        try:
            response = openai_client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=0.7
            )
            ai_reply = response.choices[0].message.content
            return {"reply": ai_reply}
        except Exception as api_err:
            logging.error(f"API Call Error: {api_err}")
            return {"reply": generate_local_response(req.message)}

    except Exception as e:
        logging.error(f"Chat error: {e}")
        return {"reply": generate_local_response(req.message)}

# Run with Uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
