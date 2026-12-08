
from typing import TypedDict, List, Dict, Any


class TravelState(TypedDict, total=False):

    # User input
    origin: str
    destination: str
    days: int
    travellers: int
    budget: float
    interests: List[str]

    # Transport preferences
    transport_mode: str

    # Destination research
    places: List[Dict[str, Any]]

    # Itinerary planning
    itinerary: List[Dict[str, Any]]

    # Budget calculation and AI review
    budget_breakdown: Dict[str, Any]
    budget_review: str

    # Agent feedback
    warnings: List[str]
    status: str
    error: str
