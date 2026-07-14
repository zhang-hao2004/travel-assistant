"""Translation tool."""

_COMMON_PHRASES = {
    "hello": {"zh": "你好", "en": "Hello", "ja": "こんにちは", "ko": "안녕하세요"},
    "thank you": {"zh": "谢谢", "en": "Thank you", "ja": "ありがとう", "ko": "감사합니다"},
    "how much": {"zh": "多少钱", "en": "How much", "ja": "いくらですか", "ko": "얼마예요"},
    "where is": {"zh": "在哪里", "en": "Where is", "ja": "どこですか", "ko": "어디예요"},
    "bathroom": {"zh": "洗手间", "en": "Bathroom", "ja": "トイレ", "ko": "화장실"},
}


def translate_text(text: str, target_lang: str = "zh") -> dict:
    """简单翻译工具 (mock with common phrases)."""
    lower = text.lower().strip()
    if lower in _COMMON_PHRASES:
        return {
            "original": text,
            "target_lang": target_lang,
            "translation": _COMMON_PHRASES[lower].get(target_lang, text),
        }
    return {
        "original": text,
        "target_lang": target_lang,
        "translation": f"[{target_lang}] {text}",
        "note": "请使用在线翻译服务获取准确结果",
    }
