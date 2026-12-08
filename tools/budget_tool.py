
def calculate_budget(
    travellers,
    days,
    hotel_per_night,
    food_per_person_per_day,
    transport_per_day,
    attraction_cost_per_person,
    intercity_transport_cost=0
):
    """
    Calculate the complete estimated travel budget.

    intercity_transport_cost:
        Round-trip journey cost for the selected transport mode.
    """

    if travellers < 1 or days < 1:
        raise ValueError("Travellers and days must be at least 1.")

    accommodation = hotel_per_night * days

    food = food_per_person_per_day * travellers * days

    # Local transport within the destination
    local_transport = transport_per_day * days

    # Journey from origin to destination and back
    intercity_transport = intercity_transport_cost

    attractions = attraction_cost_per_person * travellers

    total_transport = local_transport + intercity_transport

    total = (
        accommodation
        + food
        + total_transport
        + attractions
    )

    per_person = total / travellers

    return {
        "accommodation": accommodation,
        "food": food,
        "local_transport": local_transport,
        "intercity_transport": intercity_transport,
        "transport": total_transport,
        "attractions": attractions,
        "total_budget": round(total, 2),
        "per_person": round(per_person, 2)
    }


if __name__ == "__main__":

    result = calculate_budget(
        travellers=2,
        days=3,
        hotel_per_night=2500,
        food_per_person_per_day=600,
        transport_per_day=500,
        attraction_cost_per_person=800,
        intercity_transport_cost=7239
    )

    print("\nTRIPMATE AI BUDGET ESTIMATE")
    print("--------------------------")

    for key, value in result.items():
        print(f"{key}: ₹{value:,.2f}")
