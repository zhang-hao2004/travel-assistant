"""POI search tool."""
import random


async def search_poi(query: str, location: str, radius: int = 10000) -> dict:
    """搜索指定地点周边的 POI."""
    # Mock implementation - in production use Amap/Baidu Maps API
    mock_pois = [
        {"name": f"{location}古城", "type": "景点", "rating": 4.8, "distance": 1200},
        {"name": f"{location}博物馆", "type": "文化", "rating": 4.6, "distance": 800},
        {"name": f"{location}步行街", "type": "购物", "rating": 4.5, "distance": 500},
        {"name": f"{location}湖公园", "type": "自然", "rating": 4.7, "distance": 2000},
        {"name": f"{location}夜市", "type": "美食", "rating": 4.4, "distance": 1500},
    ]
    return {
        "query": query,
        "location": location,
        "results": mock_pois,
        "total": len(mock_pois),
    }
