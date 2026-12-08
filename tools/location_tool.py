
import re
import requests
import time
from difflib import SequenceMatcher

# ============================================================
# CONFIGURATION
# ============================================================

PHOTON_URL = "https://photon.komoot.io/api/"
WIKIPEDIA_URL = "https://en.wikipedia.org/w/api.php"

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter"
]

HEADERS = {
    "User-Agent": "TripMateAI/1.0 (AI travel itinerary planner)"
}

CITY_TYPES = {
    "city",
    "town",
    "village",
    "municipality",
    "province",
    "administrative"
}

ATTRACTION_KEYWORDS = [
    "museum", "fort", "palace", "temple", "church",
    "cathedral", "monument", "memorial", "garden",
    "park", "castle", "tower", "bridge", "square",
    "basilica", "waterfall", "beach", "mountain",
    "lake", "island", "heritage", "historic",
    "historical", "shrine", "mosque", "gallery",
    "zoo", "botanical", "national park", "old town",
    "archaeological", "sanctuary", "landmark",
    "fortress", "monastery", "citadel", "observatory",
    "mausoleum", "heritage site", "waterfront"
]

POSITIVE_CATEGORY_KEYWORDS = [
    "museums",
    "art galleries",
    "historic sites",
    "historical sites",
    "historic buildings",
    "heritage sites",
    "cultural heritage",
    "monuments",
    "memorials",
    "temples",
    "shrines",
    "churches",
    "cathedrals",
    "mosques",
    "palaces",
    "castles",
    "forts",
    "gardens",
    "botanical gardens",
    "parks",
    "national parks",
    "nature reserves",
    "waterfalls",
    "beaches",
    "landmarks",
    "archaeological sites",
    "tourist attractions",
    "protected areas",
    "religious buildings",
    "cultural properties",
    "bridges",
    "tourist destinations"
]

NEGATIVE_CATEGORY_KEYWORDS = [
    "office buildings",
    "commercial buildings",
    "shopping centres",
    "shopping centers",
    "shopping malls",
    "theatres",
    "theaters",
    "cinemas",
    "railway stations",
    "train stations",
    "bus stations",
    "corporate headquarters",
    "residential buildings",
    "apartment buildings",
    "office towers",
    "companies",
    "business centres",
    "business centers",
    "hotels",
    "restaurants",
    "schools",
    "universities",
    "hospitals",
    "research institutes",
    "research organizations",
    "research organisations",
    "government agencies",
    "government departments",
    "medical research",
    "scientific institutions",
    "administrative divisions"
]

NEGATIVE_TITLE_KEYWORDS = [
    "office building",
    "commercial building",
    "park building",
    "shopping mall",
    "shopping centre",
    "shopping center",
    "department store",
    "headquarters",
    "cinema",
    "theatre",
    "theater",
    "railway station",
    "train station",
    "bus station",
    "residential building",
    "apartment building",
    "hotel",
    "office tower",
    "corporate office",
    "research institute",
    "research centre",
    "research center",
    "research organization",
    "research organisation",
    "government agency",
    "medical research",
    "population research",
    "social security research",
    "incident",
    "battle",
    "massacre",
    "earthquake",
    "historical event",
    "political event",
    "government department",
    "ministry of",
    "national institute",
    "association",
    "organization",
    "organisation",
    "commission",
    "authority",
    "administration",
    "laboratory"
]


# ============================================================
# COMMON HELPERS
# ============================================================

def normalise_name(value):
    """Normalise text for comparison."""

    return " ".join(
        str(value).casefold().strip().split()
    )


def make_request(url, params, timeout=30, headers=None):
    """Send GET request with error handling."""

    response = requests.get(
        url,
        params=params,
        headers=headers or HEADERS,
        timeout=timeout
    )

    response.raise_for_status()

    return response.json()


def contains_keyword(text, keywords):
    """Match complete words and phrases."""

    text = normalise_name(text)

    for keyword in keywords:

        pattern = (
            r"(?<!\w)"
            + re.escape(keyword.casefold())
            + r"(?!\w)"
        )

        if re.search(pattern, text):
            return True

    return False


def parse_population(value):
    """Convert a population value into an integer."""

    if not value:
        return 0

    digits = re.sub(r"[^\d]", "", str(value))

    try:
        return int(digits) if digits else 0
    except ValueError:
        return 0


def calculate_distance_meters(lat1, lon1, lat2, lon2):
    """Calculate great-circle distance between two coordinates."""

    from math import radians, sin, cos, asin, sqrt

    earth_radius = 6371000  # Mean Earth radius in metres.

    lat1 = radians(float(lat1))
    lon1 = radians(float(lon1))
    lat2 = radians(float(lat2))
    lon2 = radians(float(lon2))

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    # Guard against tiny floating-point errors outside [0, 1].
    a = max(0.0, min(1.0, a))

    return 2 * earth_radius * asin(sqrt(a))


# ============================================================
# 1. PHOTON LOCATION SEARCH
# ============================================================

def photon_search(query, limit=30):
    """Search worldwide locations using Photon."""

    data = make_request(
        PHOTON_URL,
        params={
            "q": query,
            "limit": limit,
            "lang": "en"
        },
        timeout=30
    )

    return data.get("features", [])

def find_photon_match(attraction_name, city, country):
    """
    Find a reliable Photon match for an attraction.
    Rejects weak or potentially unrelated matches.
    """
    query = f"{attraction_name}, {city}, {country}"
    results = photon_search(query, limit=10)

    best_match = None
    best_score = 0

    excluded_types = {
        "service",
        "ticket",
        "viewpoint",
        "hotel",
        "restaurant",
        "house",
        "street"
    }

    original_name = normalise_name(attraction_name)

    for item in results:
        properties = item.get("properties", {})

        photon_name = properties.get("name", "")
        if not photon_name:
            continue

        photon_type = properties.get("osm_value", "")
        if photon_type in excluded_types:
            continue

        normalized_photon_name = normalise_name(photon_name)

        score = SequenceMatcher(
            None,
            original_name,
            normalized_photon_name
        ).ratio()

        # Require a strong match, or an exact match.
        if score > best_score:
            best_score = score
            best_match = item

    if best_match and best_score >= 0.90:
        coordinates = best_match["geometry"]["coordinates"]

        return {
            "name": best_match["properties"].get("name"),
            "latitude": coordinates[1],
            "longitude": coordinates[0],
            "similarity": round(best_score, 3)
        }

    return None


# ============================================================
# 2. INTERNATIONAL CITY IDENTIFICATION
# ============================================================

def get_destination_coordinates(destination):
    """
    Identify a city anywhere in the world.

    Examples:
        Tokyo
        Paris, France
        Zurich, Switzerland
        Jaipur, India
    """

    destination = destination.strip()

    if not destination:
        raise ValueError("Destination cannot be empty.")

    features = photon_search(destination, limit=30)

    city_part = destination.split(",")[0].strip()

    destination_name = normalise_name(destination)
    city_name = normalise_name(city_part)

    country_hint = None

    if "," in destination:
        country_hint = normalise_name(
            destination.split(",")[-1]
        )

    matches = []

    for feature in features:

        properties = feature.get("properties", {})

        name = normalise_name(
            properties.get("name", "")
        )

        if name not in [destination_name, city_name]:
            continue

        country = normalise_name(
            properties.get("country", "")
        )

        if (
            country_hint
            and country
            and country_hint not in country
        ):
            continue

        matches.append(feature)

    matches.sort(
        key=lambda feature: (
            0 if feature.get("properties", {}).get(
                "osm_value"
            ) in [
                "city",
                "town",
                "village",
                "municipality"
            ]
            else 1
        )
    )

    for feature in matches:

        properties = feature.get("properties", {})

        coordinates = feature.get(
            "geometry", {}
        ).get("coordinates", [])

        if len(coordinates) < 2:
            continue

        if properties.get("osm_value") not in CITY_TYPES:
            continue

        return {
            "name": properties.get("name", destination),
            "latitude": coordinates[1],
            "longitude": coordinates[0],
            "city": properties.get("name", destination),
            "state": properties.get("state", ""),
            "country": properties.get("country", ""),
            "country_code": properties.get(
                "countrycode", ""
            ).upper()
        }

    raise ValueError(
        f"Could not identify destination: {destination}. "
        "Try entering the city with its country."
    )


# ============================================================
# 3. COUNTRY IDENTIFICATION
# ============================================================

def get_country_information(country):
    """Identify a country using Photon."""

    country = country.strip()

    if not country:
        raise ValueError("Country cannot be empty.")

    features = photon_search(country, limit=20)

    for feature in features:

        properties = feature.get("properties", {})

        if (
            normalise_name(properties.get("name", ""))
            == normalise_name(country)
            and properties.get("osm_value") == "country"
        ):

            return {
                "name": properties.get("name", country),
                "country_code": properties.get(
                    "countrycode", ""
                ).upper()
            }

    raise ValueError(
        f"Could not identify country: {country}"
    )


# ============================================================
# 4. OVERPASS CITY DISCOVERY
# ============================================================



def build_overpass_query(country_code):
    """
    Build a query for actual cities and towns.

    France is restricted to metropolitan France
    to exclude overseas territories.
    """

    country_code = country_code.strip().upper()

    if not re.fullmatch(r"[A-Z]{2}", country_code):
        raise ValueError(
            f"Invalid ISO country code: {country_code}"
        )

    if country_code == "FR":
        geographic_filter = """
        (41.0,-5.5,51.5,9.8)
        """
    else:
        geographic_filter = ""

    return f"""
    [out:json][timeout:90];

    area
        ["ISO3166-1"="{country_code}"]
        ["admin_level"="2"]
        ->.searchArea;

    (
        node["place"~"^(city|town)$"]
            (area.searchArea){geographic_filter};

        way["place"~"^(city|town)$"]
            (area.searchArea){geographic_filter};

        relation["place"~"^(city|town)$"]
            (area.searchArea){geographic_filter};
    );

    out center tags;
    """



def query_overpass(country_code):
    """
    Query multiple Overpass servers with:
    1. POST requests
    2. Automatic retries
    3. GET fallback
    4. Response validation
    5. Detailed error reporting
    """

    query = build_overpass_query(country_code)
    errors = []

    def send_request(response):
        response.raise_for_status()

        body = response.text.strip()

        if not body:
            raise ValueError(
                f"Empty response from server. "
                f"HTTP status: {response.status_code}"
            )

        try:
            data = response.json()

        except ValueError:
            raise ValueError(
                f"Server returned invalid JSON. "
                f"HTTP status: {response.status_code}, "
                f"Content-Type: "
                f"{response.headers.get('Content-Type')}, "
                f"Response: {body[:200]}"
            )

        if not isinstance(data, dict):
            raise ValueError("Unexpected Overpass response format.")

        if "remark" in data and "elements" not in data:
            raise ValueError(
                f"Overpass server remark: {data['remark']}"
            )

        elements = data.get("elements")

        if not isinstance(elements, list):
            raise ValueError(
                "Response does not contain a valid elements list."
            )

        return elements

    for endpoint in OVERPASS_ENDPOINTS:

        print(
            f"\n[Location Tool] Trying Overpass: {endpoint}"
        )

        # Attempt POST twice with increasing delay.
        for attempt in range(1, 3):

            try:
                print(
                    f"[Location Tool] POST attempt {attempt}/2"
                )

                response = requests.post(
                    endpoint,
                    data={"data": query},
                    headers={
                        **HEADERS,
                        "Accept": "application/json"
                    },
                    timeout=(15, 120)
                )

                elements = send_request(response)

                print(
                    f"[Location Tool] Successfully retrieved "
                    f"{len(elements)} OSM elements."
                )

                return elements

            except (
                requests.RequestException,
                ValueError
            ) as error:

                message = (
                    f"{endpoint} | POST attempt {attempt}: {error}"
                )

                errors.append(message)

                print(
                    "[Location Tool] POST failed:",
                    error
                )

                if attempt < 2:
                    delay = 2 ** attempt

                    print(
                        f"[Location Tool] Retrying in {delay} seconds..."
                    )

                    time.sleep(delay)

        # Fallback: try GET if POST requests failed.
        try:
            print(
                "[Location Tool] Trying GET fallback..."
            )

            response = requests.get(
                endpoint,
                params={"data": query},
                headers={
                    **HEADERS,
                    "Accept": "application/json"
                },
                timeout=(15, 120)
            )

            elements = send_request(response)

            print(
                f"[Location Tool] GET fallback succeeded. "
                f"Retrieved {len(elements)} elements."
            )

            return elements

        except (
            requests.RequestException,
            ValueError
        ) as error:

            message = (
                f"{endpoint} | GET fallback: {error}"
            )

            errors.append(message)

            print(
                "[Location Tool] GET fallback failed:",
                error
            )

        time.sleep(2)

    raise RuntimeError(
        "All Overpass servers failed after retries "
        "and GET fallbacks.\n\n"
        + "\n".join(errors)
    )


# ============================================================
# 5. PROCESS OVERPASS CITY RESULTS
# ============================================================

def process_city_results(elements, country_info):
    """Convert Overpass elements into clean city records."""

    cities = []
    seen = set()

    for element in elements:

        tags = element.get("tags", {})

        name = (
            tags.get("name:en")
            or tags.get("name")
        )

        if not name:
            continue

        key = normalise_name(name)

        if key in seen:
            continue

        coordinates = element.get("center", {})

        # Nodes contain direct coordinates.
        latitude = element.get(
            "lat",
            coordinates.get("lat")
        )

        longitude = element.get(
            "lon",
            coordinates.get("lon")
        )

        if latitude is None or longitude is None:
            continue

        population = parse_population(
            tags.get("population")
        )

        city_type = tags.get("place", "")

        cities.append({
            "name": name,
            "country": country_info["name"],
            "country_code": country_info["country_code"],
            "latitude": float(latitude),
            "longitude": float(longitude),
            "population": population,
            "place_type": city_type
        })

        seen.add(key)

    cities.sort(
        key=lambda city: (
            city["population"] == 0,
            -city["population"],
            city["name"].casefold()
        )
    )

    return cities


# ============================================================
# 6. INTERNATIONAL CITY SEARCH
# ============================================================

def search_cities(country, limit=15):
    """
    Discover cities and towns in any supported country.

    Uses OpenStreetMap Overpass instead of Wikidata.

    Results are sorted by available population data.
    Cities without recorded population are placed after
    cities with population records.
    """

    if limit < 1:
        raise ValueError("Limit must be at least one.")

    country_info = get_country_information(country)

    country_code = country_info["country_code"]

    if not country_code:
        raise ValueError(
            f"No country code available for {country}."
        )

    elements = query_overpass(country_code)

    cities = process_city_results(
        elements,
        country_info
    )

    if not cities:
        raise ValueError(
            f"No cities or towns found in {country_info['name']}."
        )

    results = cities[:limit]

    print(
        f"[Location Tool] Found {len(results)} "
        f"cities/towns in {country_info['name']}."
    )

    return results


# ============================================================
# 7. WIKIPEDIA CATEGORY DISCOVERY
# ============================================================

def get_wikipedia_categories(titles):
    """Retrieve categories for multiple Wikipedia pages."""

    category_map = {}

    for start in range(0, len(titles), 50):

        batch = titles[start:start + 50]

        params = {
            "action": "query",
            "prop": "categories",
            "titles": "|".join(batch),
            "cllimit": "max",
            "clshow": "!hidden",
            "format": "json"
        }

        while True:

            data = make_request(
                WIKIPEDIA_URL,
                params=params,
                timeout=30
            )

            pages = data.get(
                "query", {}
            ).get("pages", {})

            for page in pages.values():

                title = page.get("title", "")

                categories = page.get(
                    "categories", []
                )

                key = normalise_name(title)

                category_map.setdefault(key, [])

                category_map[key].extend(
                    category.get("title", "")
                    for category in categories
                )

            continuation = data.get("continue")

            if not continuation:
                break

            params.update(continuation)

    return category_map


# ============================================================
# 8. ATTRACTION CLASSIFICATION
# ============================================================



def classify_attraction(title, categories):
    """
    Classify attractions using weighted Wikipedia evidence.
    Strong tourist categories receive higher scores than
    generic landmarks and infrastructure.
    """

    title_lower = normalise_name(title)

    # Reject event-related articles.
    event_title_keywords = [
        "bombing attempt",
        "terrorist attack",
        "planned attack",
        "attack attempt",
        "assassination attempt",
        "failed bombing",
        "attempted bombing",
    ]

    if contains_keyword(title_lower, event_title_keywords):
        return None

    category_text = " ".join(
        normalise_name(
            category.replace("Category:", "")
        )
        for category in categories
    )

    # Reject unrelated places.
    if contains_keyword(title_lower, NEGATIVE_TITLE_KEYWORDS):
        return None

    if contains_keyword(category_text, NEGATIVE_CATEGORY_KEYWORDS):
        return None

    # Strong tourist evidence.
    
    strong_categories = [
    "museums",
    "art galleries",
    "art museums",
    "historic sites",
    "historical sites",
    "heritage sites",
    "cultural heritage",
    "palaces",
    "castles",
    "forts",
    "temples",
    "shrines",
    "churches",
    "cathedrals",
    "mosques",
    "monasteries",
    "nunneries",
    "abbeys",
    "religious buildings",
    "religious buildings and structures",
    "religious sites",
    "christian monasteries",
    "basilicas",
    "archaeological sites",
    "national parks",
    "botanical gardens",
    "world heritage sites",
    "literary museums",
    "horological museums",
    "ethnographic museums",
    "natural history museums",
    "history museums",
    "decorative arts museums",
    "numismatic museums"
       ]


    # Secondary evidence: valid, but less conclusive.
    secondary_categories = [
        "bridges",
        "monuments",
        "memorials",
        "landmarks",
        "parks",
        "gardens",
        "tourist attractions",
        "tourist destinations",
        "protected areas"
    ]

    strong_titles = [
        "museum", "gallery", "fort", "palace",
        "temple", "church", "cathedral", "castle",
        "shrine", "mosque", "monastery",
        "basilica", "citadel", "mausoleum",
        "waterfall", "beach", "national park",
        "botanical garden", "archaeological site",
        "heritage site", "old town"
    ]

    weak_titles = [
        "bridge", "square", "tower", "park",
        "garden", "lake", "mountain", "island",
        "observatory", "waterfront", "landmark",
        "statue"
    ]

    strong_category_matches = [
        keyword for keyword in strong_categories
        if contains_keyword(category_text, [keyword])
    ]

    secondary_matches = [
        keyword for keyword in secondary_categories
        if contains_keyword(category_text, [keyword])
    ]

    strong_title_matches = [
        keyword for keyword in strong_titles
        if contains_keyword(title_lower, [keyword])
    ]

    weak_title_matches = [
        keyword for keyword in weak_titles
        if contains_keyword(title_lower, [keyword])
    ]

    # Reject unsupported generic landmarks.
    if not strong_category_matches and not secondary_matches:
        if not strong_title_matches:
            return None

    # Weighted quality score.
    score = 0

    if strong_category_matches:
        score += 6

    if secondary_matches:
        score += 2

    if strong_title_matches:
        score += 4

    if weak_title_matches:
        score += 1

    if contains_keyword(
        category_text,
        [
            "historic sites",
            "historical sites",
            "heritage sites",
            "world heritage sites"
        ]
    ):
        score += 2

    if contains_keyword(category_text, ["tourist attractions"]):
        score += 1

    # Determine attraction type.
    combined = title_lower + " " + category_text

    
    # Determine attraction type using title and Wikipedia evidence.
    combined = title_lower + " " + category_text

    if contains_keyword(
        combined,
        [
            "museum", "gallery", "art museums",
            "literary museums", "horological museums",
            "ethnographic museums", "history museums",
            "numismatic museums", "art galleries"
        ]
    ):
        attraction_type = "Museum / Art Gallery"

    elif contains_keyword(
        combined,
        [
            "temple", "shrine", "church", "mosque",
            "cathedral", "monastery", "basilica",
            "nunnery", "nunneries", "abbey", "abbeys",
            "religious buildings", "religious sites",
            "christian monasteries", "reformed churches",
            "roman catholic churches", "dominican church"
        ]
    ):
        attraction_type = "Religious Site"

    elif contains_keyword(
        combined,
        [
            "fort", "palace", "castle",
            "fortress", "citadel"
        ]
    ):
        attraction_type = "Historical Monument"

    elif contains_keyword(
        combined,
        ["garden", "park", "botanical"]
    ):
        attraction_type = "Park / Garden"

    elif contains_keyword(
        combined,
        [
            "beach", "waterfall", "mountain", "lake",
            "island", "nature reserve", "national park"
        ]
    ):
        attraction_type = "Natural Attraction"

    elif contains_keyword(
        combined,
        [
            "monument", "memorial", "heritage",
            "historic", "landmark", "archaeological",
            "bridge", "statue"
        ]
    ):
        attraction_type = "Heritage / Landmark"

    else:
        attraction_type = "Tourist Attraction"

    return {
        "category": attraction_type,
        "quality_score": score
    }

# ============================================================
# 9. INTERNATIONAL ATTRACTION DISCOVERY
# ============================================================

def search_places(destination, category=None, limit=20):
    """
    Discover tourist attractions around a destination.

    Uses:
    - Photon for destination coordinates.
    - Wikipedia GeoSearch for nearby articles.
    - Wikipedia categories for attraction validation.
    - Haversine distance verification for geographic filtering.

    Search radius: 10 km.

    Results depend on Wikipedia coverage and are
    not guaranteed to be exhaustive.
    """

    if limit < 1:
        raise ValueError("Limit must be at least one.")

    location = get_destination_coordinates(destination)

    latitude = location["latitude"]
    longitude = location["longitude"]
    search_radius_meters = 10000

    data = make_request(
        WIKIPEDIA_URL,
        params={
            "action": "query",
            "list": "geosearch",
            "gscoord": f"{latitude}|{longitude}",
            "gsradius": search_radius_meters,
            "gslimit": 100,
            "format": "json"
        },
        timeout=30
    )

    candidates = data.get(
        "query", {}
    ).get("geosearch", [])

    if not candidates:
        return []

    titles = [
        item["title"]
        for item in candidates
        if item.get("title")
    ]

    category_map = get_wikipedia_categories(titles)

    places = []
    seen = set()

    requested_category = (
        normalise_name(category)
        if category else None
    )

    for item in candidates:
        name = item.get("title", "")
        key = normalise_name(name)

        if not name or key in seen:
            continue

        # Verify that usable coordinates are present.
        attraction_lat = item.get("lat")
        attraction_lon = item.get("lon")

        if attraction_lat is None or attraction_lon is None:
            continue

        try:
            verified_distance = calculate_distance_meters(
                latitude,
                longitude,
                attraction_lat,
                attraction_lon
            )
        except (TypeError, ValueError):
            continue

        # Reject results outside the requested 10 km radius.
        if verified_distance > search_radius_meters:
            continue

        page_categories = category_map.get(key, [])

        classification = classify_attraction(
            name,
            page_categories
        )

        if not classification:
            continue

        # Reject low-confidence attractions.
        if classification["quality_score"] < 5:
            continue

        attraction_type = classification["category"]

        if requested_category:
            matches = (
                requested_category in normalise_name(attraction_type)
                or requested_category in key
                or any(
                    requested_category in normalise_name(cat)
                    for cat in page_categories
                )
            )

            if not matches:
                continue

        places.append({
            "name": name,
            "category": attraction_type,
            "latitude": float(attraction_lat),
            "longitude": float(attraction_lon),
            "city": location["city"],
            "state": location["state"],
            "country": location["country"],
            "distance_meters": round(verified_distance, 2),
            "quality_score": classification["quality_score"],
            "wikipedia_categories": page_categories
        })
        seen.add(key)

    # Correct duplicate coordinates using Photon
    coordinate_groups = {}

    for place in places:
        coordinate_key = (
            round(place["latitude"], 6),
            round(place["longitude"], 6)
        )
        coordinate_groups.setdefault(coordinate_key, []).append(place)

    for group in coordinate_groups.values():
        if len(group) < 2:
            continue

        print(
            f"[Location Tool] Duplicate coordinates detected: "
            f"{[place['name'] for place in group]}"
        )

        for place in group:
            photon_match = find_photon_match(
                place["name"],
                location["city"],
                location["country"]
            )

            if not photon_match:
                print(f"[Location Tool] No reliable Photon match for {place['name']}")
                continue

            new_lat = photon_match["latitude"]
            new_lon = photon_match["longitude"]

            new_distance = calculate_distance_meters(
                location["latitude"],
                location["longitude"],
                new_lat,
                new_lon
            )

            if new_distance > 10000:
                print(f"[Location Tool] Photon match too far away: {place['name']}")
                continue

            place["latitude"] = float(new_lat)
            place["longitude"] = float(new_lon)
            place["distance_meters"] = round(new_distance, 2)

            print(
                f"[Location Tool] Corrected {place['name']} "
                f"using Photon: {photon_match['name']}"
            )

    
    
    # Flag attractions that still share coordinates
    final_coordinate_groups = {}

    for place in places:
        coordinate_key = (
            round(place["latitude"], 6),
            round(place["longitude"], 6)
        )
        final_coordinate_groups.setdefault(
            coordinate_key, []
        ).append(place)

    for group in final_coordinate_groups.values():
        if len(group) > 1:
            shared_names = [place["name"] for place in group]

            for place in group:
                place["coordinate_warning"] = True
                place["coordinate_warning_message"] = (
                    "Coordinates are shared with: "
                    + ", ".join(
                        name for name in shared_names
                        if name != place["name"]
                    )
                )

            print(
                f"[Location Tool] WARNING: Shared coordinates remain "
                f"for {shared_names}"
            )
        else:
            group[0]["coordinate_warning"] = False
            group[0]["coordinate_warning_message"] = None

    places.sort(
        key=lambda place: (
            -place["quality_score"],
            place["distance_meters"]
        )
    )

    results = places[:limit]

    print(
        f"[Location Tool] Discovered {len(results)} "
        f"qualified attractions near {location['city']}."
    )

    return results


# ============================================================
# 10. TESTING
# ============================================================

if __name__ == "__main__":

    print("\n========== TRIPMATE LOCATION ENGINE TEST ==========")

    # TEST 1: Tokyo identification
    print("\nTEST 1: Tokyo city detection")

    try:

        result = get_destination_coordinates("Tokyo")

        print("SUCCESS:", result)

    except Exception as error:

        print("FAILED:", error)

    # TEST 2: Switzerland
    print("\nTEST 2: Switzerland city discovery")

    try:

        cities = search_cities(
            "Switzerland",
            limit=15
        )

        for index, city in enumerate(cities, start=1):

            population = (
                f"{city['population']:,}"
                if city["population"]
                else "Not available"
            )

            print(
                f"{index}. {city['name']} "
                f"| Population: {population} "
                f"| Type: {city['place_type']}"
            )

    except Exception as error:

        print("FAILED:", error)

    # TEST 3: Japan
    print("\nTEST 3: Japan city discovery")

    try:

        cities = search_cities(
            "Japan",
            limit=15
        )

        for index, city in enumerate(cities, start=1):

            population = (
                f"{city['population']:,}"
                if city["population"]
                else "Not available"
            )

            print(
                f"{index}. {city['name']} "
                f"| Population: {population} "
                f"| Type: {city['place_type']}"
            )

    except Exception as error:

        print("FAILED:", error)

    # TEST 4: Tokyo attractions
    print("\nTEST 4: Tokyo attraction quality")

    try:

        attractions = search_places(
            "Tokyo",
            limit=20
        )

        for index, place in enumerate(
            attractions,
            start=1
        ):

            print(
                f"{index}. {place['name']} "
                f"| {place['category']} "
                f"| {place['distance_meters']} m"
            )

        print(
            f"\nQualified attractions: {len(attractions)}"
        )

    except Exception as error:

        print("FAILED:", error)

    # TEST 5: France
    print("\nTEST 5: France city discovery")

    try:

        cities = search_cities(
            "France",
            limit=15
        )

        for index, city in enumerate(cities, start=1):

            population = (
                f"{city['population']:,}"
                if city["population"]
                else "Not available"
            )

            print(
                f"{index}. {city['name']} "
                f"| Population: {population} "
                f"| Type: {city['place_type']}"
            )

    except Exception as error:

        print("FAILED:", error)

    # TEST 6: Paris
    print("\nTEST 6: Paris, France")

    try:

        paris = get_destination_coordinates(
            "Paris, France"
        )

        print("SUCCESS:", paris)

    except Exception as error:

        print("FAILED:", error)

    print("\n========== TESTING COMPLETED ==========")
