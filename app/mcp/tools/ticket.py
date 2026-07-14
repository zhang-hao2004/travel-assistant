"""Ticket query tool."""
import random


async def query_ticket(attraction: str, date: str = "") -> dict:
    """查询景点门票."""
    base_price = random.randint(50, 200)
    return {
        "attraction": attraction,
        "date": date or "今日",
        "adult_price": base_price,
        "student_price": int(base_price * 0.5),
        "senior_price": int(base_price * 0.6),
        "open_time": "08:30-17:30",
        "book_url": f"https://example.com/ticket/{attraction}",
    }
