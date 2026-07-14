"""Weather query tool."""
import httpx
import json


async def get_weather(city: str, days: int = 3) -> dict:
    """查询指定城市未来几天的天气 (using wttr.in)."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                f"https://wttr.in/{city}",
                params={"format": "j1"}
            )
            resp.raise_for_status()
            data = resp.json()
    except Exception as e:
        # Fallback mock data
        return {
            "city": city,
            "forecast": [
                {"date": "今天", "max_temp": "25°C", "min_temp": "18°C", "desc": "晴朗"},
                {"date": "明天", "max_temp": "26°C", "min_temp": "19°C", "desc": "多云"},
                {"date": "后天", "max_temp": "24°C", "min_temp": "17°C", "desc": "小雨"},
            ],
            "note": f"使用模拟数据 (真实API错误: {e})"
        }

    forecast = []
    for day in data.get("weather", [])[:days]:
        forecast.append({
            "date": day["date"],
            "max_temp": day["maxtempC"] + "°C",
            "min_temp": day["mintempC"] + "°C",
            "desc": day["hourly"][4]["weatherDesc"][0]["value"]
        })
    return {"city": city, "forecast": forecast}
