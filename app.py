from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
import urllib.request
import urllib.error
import json
import base64
import struct

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# حط هنا مفتاح Gemini API الدائم (اللي بيبدأ بـ AIzaSy) من ملف config.local.php
GEMINI_TOKEN = "AQ.Ab8RN6IoRUhgjZDOlxKqioegkC6ZDM8Z9ozVHe7QYsCC1k6cPQ"

def pcm_to_wav(pcm_data: bytes, sample_rate: int = 24000) -> bytes:
    num_channels = 1
    bits_per_sample = 16
    byte_rate = sample_rate * num_channels * bits_per_sample // 8
    block_align = num_channels * bits_per_sample // 8
    data_size = len(pcm_data)
    header = struct.pack(
        '<4sI4s4sIHHIIHH4sI',
        b'RIFF', 36 + data_size, b'WAVE', b'fmt ', 16, 1,
        num_channels, sample_rate, byte_rate, block_align,
        bits_per_sample, b'data', data_size
    )
    return header + pcm_data

@app.get("/")
def home():
    return {"status": "Saadoun Gemini Human TTS is running!"}

@app.get("/tts")
def generate_gemini_tts(text: str, voice: str = "Puck"):
    api_host = "https://googleapis.com"
    api_path = "/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
    url = "https://" + api_host + api_path
    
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

    headers = {"Content-Type": "application/json"}
    if GEMINI_TOKEN.startswith("AIza"):
        url += f"?key={GEMINI_TOKEN}"
    else:
        headers["Authorization"] = f"Bearer {GEMINI_TOKEN}"

    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            audio_b64 = result["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
            raw_pcm = base64.b64decode(audio_b64)
            wav_bytes = pcm_to_wav(raw_pcm, 24000)
            return Response(content=wav_bytes, media_type="audio/wav")
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        raise HTTPException(status_code=e.code, detail=err_body)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
