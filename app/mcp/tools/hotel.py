"""Hotel query tool."""
import random


async def search_hotels(city: str, check_in: str, check_out: str, budget: int = 500) -> dict:
    """搜索城市酒店."""
    # Mock implementation
    hotels = [
        {"name": f"{city}国际大酒店", "rating": 4.8, "price": int(budget * 1.5), "area": "市中心"},
        {"name": f"{city}精品民宿", "rating": 4.6, "price": int(budget * 0.8), "area": "古城区"},
        {"name": f"{city}快捷酒店", "rating": 4.2, "price": int(budget * 0.5), "area": "火车站附近"},
        {"name": f"{city}度假村", "rating": 4.7, "price": int(budget * 1.2), "area": "郊区"},
    ]
    return {
        "city": city,
        "check_in": check_in,
        "check_out": check_out,
        "hotels": hotels,
    }
