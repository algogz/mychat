from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

# Pydantic models
class TranslateRequest(BaseModel):
    text: str
    source_lang: Optional[str] = "auto"
    target_lang: str = "en"

class TranslateResponse(BaseModel):
    original_text: str
    translated_text: str
    source_lang: str
    target_lang: str

# Mock translation function (in real implementation, use Google Translate API, etc.)
def mock_translate(text: str, source_lang: str, target_lang: str) -> str:
    """Mock translation function"""
    translations = {
        ("zh", "en"): {
            "你好": "Hello",
            "谢谢": "Thank you",
            "再见": "Goodbye",
        },
        ("en", "zh"): {
            "Hello": "你好",
            "Thank you": "谢谢",
            "Goodbye": "再见",
        }
    }
    
    # Simple mock translation
    if (source_lang, target_lang) in translations:
        return translations[(source_lang, target_lang)].get(text, f"[Translated from {source_lang} to {target_lang}]: {text}")
    
    return f"[Translated from {source_lang} to {target_lang}]: {text}"

def detect_language(text: str) -> str:
    """Mock language detection"""
    # Simple detection based on character presence
    if any('\u4e00' <= char <= '\u9fff' for char in text):
        return "zh"
    return "en"

@router.post("/", response_model=TranslateResponse)
async def translate_text(request: TranslateRequest):
    """Translate text from source language to target language"""
    
    # Auto-detect source language if not specified
    if request.source_lang == "auto":
        detected_lang = detect_language(request.text)
    else:
        detected_lang = request.source_lang
    
    # Perform translation
    translated_text = mock_translate(request.text, detected_lang, request.target_lang)
    
    return TranslateResponse(
        original_text=request.text,
        translated_text=translated_text,
        source_lang=detected_lang,
        target_lang=request.target_lang
    )

@router.get("/languages")
async def get_supported_languages():
    """Get list of supported languages"""
    return {
        "languages": [
            {"code": "en", "name": "English"},
            {"code": "zh", "name": "Chinese"},
            {"code": "es", "name": "Spanish"},
            {"code": "fr", "name": "French"},
            {"code": "de", "name": "German"},
            {"code": "ja", "name": "Japanese"},
            {"code": "ko", "name": "Korean"},
        ]
    }
