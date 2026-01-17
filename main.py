import os
import json
import requests
from fastapi import FastAPI, Query
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()

# 設定檔案路徑在 Docker 內部的 /app/data 資料夾
HISTORY_FILE = "/app/data/chat_history.json"

# --- 1. 啟動時自動讀取舊檔 ---
if os.path.exists(HISTORY_FILE):
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            chat_history = json.load(f)
    except Exception:
        chat_history = []
else:
    chat_history = []

USE_LOCAL = os.getenv("USE_LOCAL", "true").lower() == "true"

@app.get("/chat")
def chat(prompt: str = Query(..., description="你想問 AI 的問題")):
    global chat_history
    chat_history.append({"role": "user", "content": prompt})
    
    try:
        if USE_LOCAL:
            # 這裡確保 model 是你電腦有的 gpt-oss:20b
            OLLAMA_URL = "http://host.docker.internal:11434/api/chat"
            payload = {"model": "gpt-oss:20b", "messages": chat_history, "stream": False}
            response = requests.post(OLLAMA_URL, json=payload, timeout=60)
            ai_reply = response.json().get("message", {}).get("content")
        else:
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            response = client.chat.completions.create(model="gpt-4o-mini", messages=chat_history)
            ai_reply = response.choices[0].message.content

        chat_history.append({"role": "assistant", "content": ai_reply})
        
        # --- 2. 存檔到硬碟 (關鍵動作) ---
        os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(chat_history, f, ensure_ascii=False, indent=2)
        
        return {"history_count": len(chat_history), "reply": ai_reply}

    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/reset")
def reset_history():
    global chat_history
    chat_history = []
    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)
    return {"message": "記憶已清空且硬碟存檔已刪除"}