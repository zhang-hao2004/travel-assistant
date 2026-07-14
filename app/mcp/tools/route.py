"""Transport route planning tool."""
import random


async def get_route(origin: str, destination: str, mode: str = "driving") -> dict:
    """计算两地之间的交通路线和时间."""
    # Mock implementation - in production use Amap/Baidu Maps API
    distance_km = random.randint(5, 50)
    if mode == "driving":
        duration_min = distance_km * 2 + random.randint(5, 15)
    elif mode == "transit":
        duration_min = distance_km * 4 + random.randint(10, 30)
    else:
        duration_min = distance_km * 12 + random.randint(0, 10)

    return {
        "origin": origin,
        "destination": destination,
        "mode": mode,
        "distance_km": distance_km,
        "duration_min": duration_min,
        "route": f"从{origin}到{destination}约{distance_km}公里，预计{duration_min}分钟",
    }
