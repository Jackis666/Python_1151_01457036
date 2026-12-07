import requests

# 城市名稱 -> (緯度, 經度)
CITIES = {
    "基隆": (25.1276, 121.7392),
    "台北": (25.0330, 121.5654),
    "台中": (24.1477, 120.6736),
    "高雄": (22.6273, 120.3014),
}
API = "https://api.open-meteo.com/v1/forecast"


def get_weather(lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,wind_speed_10m",
        "timezone": "Asia/Taipei",
    }
    resp = requests.get(API, params=params, timeout=10)
    resp.raise_for_status()
    cur = resp.json()["current"]
    return cur["temperature_2m"], cur["wind_speed_10m"]


def main():
    results = {}
    print("===== 各縣市即時天氣查詢 =====")
    for name, (lat, lon) in CITIES.items():
        temp, wind = get_weather(lat, lon)
        results[name] = temp
        print(f"{name}：氣溫 {temp:.1f} °C，風速 {wind:.1f} km/h")

    hottest = max(results, key=results.get)
    coldest = min(results, key=results.get)
    print("\n===== 氣溫比較 =====")
    print(f"最高氣溫：{hottest} {results[hottest]:.1f} °C")
    print(f"最低氣溫：{coldest} {results[coldest]:.1f} °C")


if __name__ == "__main__":
    main()