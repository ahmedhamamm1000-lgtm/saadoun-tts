from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
import urllib.request
import json
import base64

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# التوكن / المفتاح الخاص بك
GEMINI_TOKEN = "AQ.Ab8RN6IoRUhgjZDOlxKqioegkC6ZDM8Z9ozVHe7QYsCC1k6cPQ"

@app.get("/")
def home():
    return {"status": "Saadoun Gemini Human TTS is running!"}

@app.get("/tts")
def generate_gemini_tts(text: str, voice: str = "Puck"):
    # الأصوات المتاحة في Gemini: Puck (شاب حيوي), Kore (شابة ناعمة), Fenrir (رجل عميق), Aoede (بنت دافئة)
    url = "https://googleapis.com"
    
    prompt_text = f"اقرأ النص التالي بلهجة مصرية عامية طبيعية جداً، ناعمة، وحيوية ومليئة بالمشاعر بدون أي نبرة آلية:\n{text}"
    
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": voice
                    }
                }
            }
        }
    }

    headers = {
        "Content-Type": "application/json"
    }
    
    # دعم التوكن سواء كان API Key يبدأ بـ AIza أو OAuth Token
    if GEMINI_TOKEN.startswith("AIza"):
        url += f"?key={GEMINI_TOKEN}"
    else:
        headers["Authorization"] = f"Bearer {GEMINI_TOKEN}"

    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            audio_b64 = result["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
            audio_bytes = base64.b64decode(audio_b64)
            return Response(content=audio_bytes, media_type="audio/wav")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
