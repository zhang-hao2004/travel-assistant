"""Emergency info query tool."""


async def get_emergency_info(city: str) -> dict:
    """获取城市紧急联系信息."""
    return {
        "city": city,
        "police": "110",
        "ambulance": "120",
        "fire": "119",
        "tourist_hotline": "12301",
        "nearest_hospital": f"{city}第一人民医院 (模拟数据)",
        "embassy_hotline": "+86-10-12308",
    }
