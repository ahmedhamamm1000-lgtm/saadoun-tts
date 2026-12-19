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

def clean_egyptian_text(text: str) -> str:
    # تنظيف الرموز وتحسين الوقفات عشان النطق يكون متصل وناعم
    text = re.sub(r'[*#_`~]', '', text)
    text = text.replace('،', ', ')
    text = text.replace('؟', '? ')
    text = text.replace('!', '! ')
    return text.strip()

@app.get("/")
def home():
    return {
        "status": "Saadoun Egyptian TTS is running!",
        "voices": ["ar-EG-ShakirNeural", "ar-EG-SalmaNeural"]
    }

@app.get("/tts")
async def generate_tts(text: str, voice: str = "ar-EG-ShakirNeural"):
    clean_text = clean_egyptian_text(text)
    
    # استخدام الصوت المصري الأصلي بدون تشويه التردد عشان يطلع طبيعي 100%
    communicate = edge_tts.Communicate(text=clean_text, voice=voice)
    
    audio_data = b""
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data += chunk["data"]
            
    return Response(content=audio_data, media_type="audio/mpeg")
