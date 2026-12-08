
from tools.budget_tool import calculate_budget
from tools.transport_tool import estimate_transport_cost
from agents.llm_client import generate_response


def budget_agent(state):
    """
    Calculate trip expenses, estimate intercity transport
    and generate AI-powered budget advice.
    """

    print("\n[Budget Agent] Calculating and reviewing budget...")

    travellers = state.get("travellers", 1)
    days = state.get("days", 1)
    budget = state.get("budget", 0)

    origin = state.get("origin", "").strip()
    destination = state.get("destination", "your destination")
    transport_mode = state.get("transport_mode", "").lower()

    if travellers < 1 or days < 1:
        return {
            "budget_breakdown": {},
            "warnings": [
                "Travellers and trip duration must be positive."
            ],
            "status": "failed"
        }

    if budget < 0:
        return {
            "budget_breakdown": {},
            "warnings": ["Budget cannot be negative."],
            "status": "failed"
        }

    warnings = []
    intercity_cost = 0
    transport_estimate = {}
    estimate_complete = True

    # STEP 1: Calculate intercity transport
    if not origin or not transport_mode:

        estimate_complete = False

        warnings.append(
            "Starting location or transport mode was not provided. "
            "Intercity transport is excluded from this estimate."
        )

    elif transport_mode in ["car", "cab", "bike"]:

        try:
            transport_estimate = estimate_transport_cost(
                origin=origin,
                destination=destination,
                mode=transport_mode,
                travellers=travellers
            )

            intercity_cost = transport_estimate[
                "round_trip_estimated_cost"
            ]

            print(
                f"[Budget Agent] {transport_mode.title()} "
                f"round-trip estimate: ₹{intercity_cost}"
            )

        except Exception as error:

            estimate_complete = False

            warnings.append(
                f"Intercity transport calculation failed: {error}"
            )

    elif transport_mode in ["bus", "train", "flight"]:

        estimate_complete = False

        transport_estimate = {
            "mode": transport_mode,
            "status": "fare_data_required",
            "message": (
                "Route-specific fare data is not connected yet."
            )
        }

        warnings.append(
            f"{transport_mode.title()} fare is unavailable. "
            "Intercity transport is excluded from the total."
        )

    else:

        estimate_complete = False

        warnings.append(
            f"Unsupported transport mode: {transport_mode}"
        )

    # STEP 2: Calculate the remaining trip expenses
    result = calculate_budget(
        travellers=travellers,
        days=days,
        hotel_per_night=2500,
        food_per_person_per_day=600,
        transport_per_day=500,
        attraction_cost_per_person=800,
        intercity_transport_cost=intercity_cost
    )

    # STEP 3: Determine budget status
    total = result["total_budget"]

    if not estimate_complete:

        budget_status = "incomplete_estimate"

        warnings.append(
            "The displayed total excludes unavailable "
            "intercity transport costs."
        )

    elif budget > 0 and total > budget:

        warnings.append(
            f"Estimated budget exceeds your limit by "
            f"₹{total - budget}."
        )

        budget_status = "over_budget"

    elif budget > 0:

        warnings.append(
            "Estimated trip cost is within your budget."
        )

        budget_status = "within_budget"

    else:

        budget_status = "budget_not_provided"

    # STEP 4: Generate AI budget review
    prompt = f"""
You are TripMate's expert travel budget advisor.

Origin: {origin or "Not provided"}
Destination: {destination}
Transport mode: {transport_mode or "Not selected"}
Travellers: {travellers}
Duration: {days} days
User budget: ₹{budget}

Estimated expense breakdown:
{result}

Intercity transport estimate:
{transport_estimate}

Budget status: {budget_status}
Is the estimate complete? {estimate_complete}

Instructions:

1. Explain the expense breakdown.
2. Clearly distinguish intercity and local transport.
3. If the estimate is incomplete, explicitly explain
   which costs are missing.
4. Never claim the trip is affordable if the estimate
   is incomplete.
5. If the estimate is complete, compare it with the
   user's budget.
6. Suggest practical cost-saving methods.
7. Never invent confirmed fares or prices.
8. Do not change the supplied calculations.

Return a clear and concise budget review.
"""

    try:

        ai_review = generate_response(prompt)

    except Exception as error:

        print(f"[Budget Agent] Gemini error: {error}")

        ai_review = (
            "Budget calculation completed. "
            "AI budget review is temporarily unavailable."
        )

        warnings.append(
            "Gemini budget review was unavailable."
        )

    print(f"[Budget Agent] Estimated cost: ₹{total}")

    return {
        "budget_breakdown": result,
        "transport_estimate": transport_estimate,
        "budget_review": ai_review,
        "warnings": warnings,
        "status": (
            "budget_review_completed"
            if estimate_complete
            else "budget_estimate_incomplete"
        )
    }
