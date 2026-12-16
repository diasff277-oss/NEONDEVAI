import os
from typing import List, Dict
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="NEONDEVAI API")

class ChatRequest(BaseModel):
    model: str
    messages: List[Dict[str, str]]

def openai_compatible(base_url, api_key, model, messages):
    if not api_key:
        raise RuntimeError("Для выбранного провайдера не задан API-ключ в переменных окружения.")
    response = requests.post(
        base_url.rstrip("/") + "/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": model, "messages": messages},
        timeout=90,
    )
    if not response.ok:
        raise RuntimeError(f"Провайдер вернул {response.status_code}: {response.text[:400]}")
    return response.json()["choices"][0]["message"]["content"]

@app.get("/health")
def health():
    return {"ok": True, "service": "NEONDEVAI"}

@app.post("/chat")
def chat(body: ChatRequest):
    try:
        name = body.model.lower()
        if name == "gemini":
            key = os.getenv("GEMINI_API_KEY")
            model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
            if not key:
                raise RuntimeError("Не задан GEMINI_API_KEY.")
            prompt = "\n".join(
                ("Пользователь: " if m.get("role") == "user" else "Ассистент: ") + m.get("content", "")
                for m in body.messages
            )
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            r = requests.post(url, json={"contents":[{"parts":[{"text":prompt}]}]}, timeout=90)
            if not r.ok:
                raise RuntimeError(f"Gemini вернул {r.status_code}: {r.text[:400]}")
            reply = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        else:
            configs = {
                "deepseek": ("https://api.deepseek.com", "DEEPSEEK_API_KEY", os.getenv("DEEPSEEK_MODEL", "deepseek-chat")),
                "chatgpt": ("https://api.openai.com/v1", "OPENAI_API_KEY", os.getenv("OPENAI_MODEL", "gpt-4o-mini")),
                "claude": ("https://api.anthropic.com/v1", "ANTHROPIC_API_KEY", os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")),
                "grok": ("https://api.x.ai/v1", "XAI_API_KEY", os.getenv("XAI_MODEL", "grok-2-latest")),
                "qwen": ("https://dashscope-intl.aliyuncs.com/compatible-mode/v1", "DASHSCOPE_API_KEY", os.getenv("QWEN_MODEL", "qwen-plus")),
                "mistral": ("https://api.mistral.ai/v1", "MISTRAL_API_KEY", os.getenv("MISTRAL_MODEL", "mistral-small-latest")),
            }
            if name not in configs:
                raise RuntimeError("Неизвестная модель.")
            base, env_key, model = configs[name]
            reply = openai_compatible(base, os.getenv(env_key), model, body.messages)
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
