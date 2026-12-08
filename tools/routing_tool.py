
import requests

OSRM_URL = "https://router.project-osrm.org/route/v1/driving"


def calculate_route(start_lat, start_lon, end_lat, end_lon):
    """
    Calculate driving distance and duration between two coordinates.
    """

    coordinates = (
        f"{start_lon},{start_lat};{end_lon},{end_lat}"
    )

    url = f"{OSRM_URL}/{coordinates}"

    try:
        response = requests.get(
            url,
            params={"overview": "false"},
            headers={"User-Agent": "TripMateAI/1.0"},
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        if data.get("code") != "Ok" or not data.get("routes"):
            return {"error": "No route found"}

        route = data["routes"][0]

        return {
            "distance_km": round(route["distance"] / 1000, 2),
            "duration_minutes": round(route["duration"] / 60, 2)
        }

    except requests.RequestException as error:
        return {"error": str(error)}


if __name__ == "__main__":
    # Jaipur City Palace to Hawa Mahal
    result = calculate_route(
        26.9258, 75.8237,
        26.9239, 75.8267
    )

    print("Route Result:", result)
