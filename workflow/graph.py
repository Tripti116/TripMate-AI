
from langgraph.graph import StateGraph, START, END

from workflow.state import TravelState
from agents.destination_agent import destination_agent
from agents.itinerary_agent import itinerary_agent
from agents.budget_agent import budget_agent


def destination_node(state: TravelState):
    result = destination_agent(state)

    return {
        **result,
        "warnings": state.get("warnings", []) + result.get("warnings", [])
    }


def itinerary_node(state: TravelState):
    result = itinerary_agent(state)

    return {
        **result,
        "warnings": state.get("warnings", []) + result.get("warnings", [])
    }


def budget_node(state: TravelState):
    result = budget_agent(state)

    return {
        **result,
        "warnings": state.get("warnings", []) + result.get("warnings", [])
    }


def create_workflow():
    """
    Build and compile the TripMate multi-agent workflow.
    """

    graph = StateGraph(TravelState)

    # Register specialised agents as workflow nodes
    graph.add_node("destination_agent", destination_node)
    graph.add_node("itinerary_agent", itinerary_node)
    graph.add_node("budget_agent", budget_node)

    # Define execution sequence
    graph.add_edge(START, "destination_agent")
    graph.add_edge("destination_agent", "itinerary_agent")
    graph.add_edge("itinerary_agent", "budget_agent")
    graph.add_edge("budget_agent", END)

    return graph.compile()


# Compiled workflow
tripmate_workflow = create_workflow()
