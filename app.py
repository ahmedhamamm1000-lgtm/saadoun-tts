from fastapi import FastAPI
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
import edge_tts
import re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# إعدادات الـ 4 شخصيات المصرية الاحترافية
PROFILES = {
    "child": {
        "voice": "ar-EG-SalmaNeural",
        "pitch": "+38Hz",
        "rate": "+14%"
    },
    "youth": {
        "voice": "ar-EG-ShakirNeural",
        "pitch": "+6Hz",
        "rate": "+8%"
    },
    "girl": {
        "voice": "ar-EG-SalmaNeural",
        "pitch": "+4Hz",
        "rate": "+7%"
    },
    "middle_age": {
        "voice": "ar-EG-ShakirNeural",
        "pitch": "-16Hz",
        "rate": "-3%"
    }
}

def make_egyptian_natural(text: str) -> str:
    # تنظيف الرموز وتحسين الوقفات عشان النطق يكون ناعم وطبيعي
    text = re.sub(r'[*#_`~]', '', text)
    text = text.replace('،', ', ')
    text = text.replace('؟', '? ')
    text = text.replace('!', '! ')
    return text.strip()

@app.get("/")
def home():
    return {
        "status": "Saadoun Multi-Voice Egyptian TTS is running!",
        "available_roles": list(PROFILES.keys())
    }

@app.get("/tts")
async def generate_tts(text: str, role: str = "youth", voice: str = None):
    clean_text = make_egyptian_natural(text)
    
    # اختيار البروفايل حسب الدور المطلوب (child, youth, girl, middle_age)
    profile = PROFILES.get(role, PROFILES["youth"])
    selected_voice = voice if voice else profile["voice"]
    pitch = profile["pitch"]
    rate = profile["rate"]

    communicate = edge_tts.Communicate(
        text=clean_text,
        voice=selected_voice,
        pitch=pitch,
        rate=rate
    )
    
    audio_data = b""
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data += chunk["data"]
            
    return Response(content=audio_data, media_type="audio/mpeg")
