
import streamlit as st

from workflow.graph import tripmate_workflow


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="TripMate AI",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>
    .main-title {
        font-size: 42px;
        font-weight: 800;
        color: #2563eb;
        margin-bottom: 0;
    }

    .subtitle {
        font-size: 17px;
        color: #64748b;
        margin-top: 5px;
    }

    .section-description {
        color: #64748b;
        font-size: 14px;
    }

    div[data-testid="stMetric"] {
        background-color: rgba(128,128,128,0.08);
        padding: 15px;
        border-radius: 12px;
    }

    .stButton button {
        border-radius: 10px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# =====================================================
# HEADER
# =====================================================

st.markdown(
    '<div class="main-title">✈️ TripMate AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your intelligent multi-agent travel planning assistant'
    '</div>',
    unsafe_allow_html=True
)

st.write(
    "Discover destinations, generate personalized itineraries "
    "and estimate your complete travel budget."
)

st.divider()


# =====================================================
# SIDEBAR - TRIP INPUTS
# =====================================================

st.sidebar.title("🌍 Plan Your Trip")

st.sidebar.subheader("Journey Details")

origin = st.sidebar.text_input(
    "Starting Location",
    placeholder="e.g. Delhi"
)

destination = st.sidebar.text_input(
    "Destination",
    placeholder="e.g. Jaipur"
)

transport_mode = st.sidebar.selectbox(
    "Mode of Transport",
    ["car", "cab", "bike", "bus", "train", "flight"],
    format_func=lambda mode: {
        "car": "🚗 Car",
        "cab": "🚕 Cab",
        "bike": "🏍️ Bike",
        "bus": "🚌 Bus",
        "train": "🚆 Train",
        "flight": "✈️ Flight"
    }[mode]
)

st.sidebar.caption(
    "Journey cost includes a return trip. "
    "Bus, train and flight fares require fare data "
    "that is not connected yet."
)

st.sidebar.divider()

st.sidebar.subheader("Trip Preferences")

days = st.sidebar.number_input(
    "Number of Days",
    min_value=1,
    max_value=30,
    value=3
)

travellers = st.sidebar.number_input(
    "Number of Travellers",
    min_value=1,
    max_value=20,
    value=2
)

budget = st.sidebar.number_input(
    "Total Budget (₹)",
    min_value=0,
    value=20000,
    step=1000
)

interests = st.sidebar.multiselect(
    "Your Interests",
    [
        "history",
        "architecture",
        "nature",
        "adventure",
        "food",
        "shopping",
        "religion",
        "culture",
        "museums"
    ],
    default=["history", "architecture"]
)

st.sidebar.divider()

generate = st.sidebar.button(
    "✨ Generate My Trip",
    use_container_width=True,
    type="primary"
)


# =====================================================
# GENERATE TRIP USING LANGGRAPH
# =====================================================

if generate:

    if not origin.strip():
        st.sidebar.error("Please enter your starting location.")

    elif not destination.strip():
        st.sidebar.error("Please enter your destination.")

    elif origin.strip().lower() == destination.strip().lower():
        st.sidebar.error(
            "Starting location and destination must be different."
        )

    else:

        with st.spinner(
            "🤖 TripMate agents are planning your journey..."
        ):

            try:

                trip_input = {
                    "origin": origin.strip(),
                    "destination": destination.strip(),
                    "transport_mode": transport_mode,
                    "days": int(days),
                    "travellers": int(travellers),
                    "budget": float(budget),
                    "interests": interests,
                    "warnings": []
                }

                result = tripmate_workflow.invoke(trip_input)

                st.session_state["trip_result"] = result
                st.session_state["trip_inputs"] = trip_input

                st.success("Your trip has been generated successfully!")

            except Exception as error:

                st.error(
                    f"Trip generation failed: {str(error)}"
                )


# =====================================================
# DISPLAY GENERATED RESULTS
# =====================================================

if "trip_result" in st.session_state:

    result = st.session_state["trip_result"]
    trip_inputs = st.session_state["trip_inputs"]

    places = result.get("places", [])
    itinerary = result.get("itinerary", [])
    budget_data = result.get("budget_breakdown", {})
    transport_data = result.get("transport_estimate", {})

    trip_origin = trip_inputs["origin"]
    trip_destination = trip_inputs["destination"]
    trip_mode = trip_inputs["transport_mode"]
    trip_days = trip_inputs["days"]
    trip_travellers = trip_inputs["travellers"]
    trip_budget = trip_inputs["budget"]

    # -------------------------------------------------
    # TRIP OVERVIEW
    # -------------------------------------------------

    st.header("📍 Your Trip Overview")

    st.markdown(
        f"**{trip_origin} → {trip_destination}**"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Duration",
        f"{trip_days} Days"
    )

    col2.metric(
        "Travellers",
        trip_travellers
    )

    col3.metric(
        "Attractions",
        len(places)
    )

    col4.metric(
        "Transport",
        trip_mode.title()
    )

    st.divider()

    # -------------------------------------------------
    # TRANSPORT DETAILS
    # -------------------------------------------------

    st.header("🚗 Journey Transport Details")

    if transport_data:

        if "round_trip_estimated_cost" in transport_data:

            t1, t2, t3 = st.columns(3)

            t1.metric(
                "One-way Distance",
                f"{transport_data.get('distance_one_way_km', 0)} km"
            )

            t2.metric(
                "One-way Duration",
                f"{transport_data.get('duration_one_way_minutes', 0):.0f} min"
            )

            t3.metric(
                "Round-trip Estimate",
                f"₹{transport_data.get('round_trip_estimated_cost', 0):,.0f}"
            )

            st.caption(
                f"Estimated vehicle cost for a return journey "
                f"using {trip_mode}. "
                f"Rate assumptions are illustrative, not live fares."
            )

        elif transport_data.get("status") == "fare_data_required":

            st.warning(
                f"{trip_mode.title()} fare data is not connected yet. "
                "The intercity journey cost is excluded from your "
                "budget total."
            )

            st.info(transport_data.get("message", ""))

        else:

            st.warning(
                "Journey transport information is unavailable."
            )

    else:

        st.warning(
            "No intercity transport estimate was generated."
        )

    st.divider()

    # -------------------------------------------------
    # AI-GENERATED ITINERARY
    # -------------------------------------------------

    st.header("🗓️ Your AI-Generated Itinerary")

    if itinerary:

        for day in itinerary:

            with st.container(border=True):

                st.subheader(f"Day {day['day']}")

                st.write(
                    day.get("day_summary", "")
                )

                st.markdown("#### Daily Schedule")

                for activity in day.get("schedule", []):

                    st.markdown(
                        f"**{activity.get('time', 'Flexible')} "
                        f"— {activity.get('place', 'Attraction')}**"
                    )

                    st.write(
                        activity.get("description", "")
                    )

                st.divider()

                st.caption(
                    f"Estimated route distance: "
                    f"{day.get('total_route_distance_km', 0)} km"
                )

    else:

        st.info("No itinerary was generated.")

    st.divider()

    # -------------------------------------------------
    # RECOMMENDED ATTRACTIONS
    # -------------------------------------------------

    st.header("📌 Recommended Attractions")

    if places:

        for index, place in enumerate(places, start=1):

            with st.expander(
                f"{index}. {place['name']}"
            ):

                st.write(
                    place.get(
                        "ai_reason",
                        "Recommended attraction."
                    )
                )

                st.caption(
                    f"Coordinates: "
                    f"{place['latitude']}, "
                    f"{place['longitude']}"
                )

    else:

        st.info("No attractions are available.")

    st.divider()

    # -------------------------------------------------
    # INTERACTIVE MAP
    # -------------------------------------------------

    st.header("🗺️ Attraction Map")

    if places:

        import html
        import folium
        from folium.plugins import MarkerCluster
        from streamlit_folium import st_folium

        # Keep only attractions with usable numeric coordinates.
        mapped_places = []
        for place in places:
            try:
                latitude = float(place["latitude"])
                longitude = float(place["longitude"])
            except (KeyError, TypeError, ValueError):
                continue

            if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                continue

            mapped_places.append((place, latitude, longitude))

        if not mapped_places:
            st.warning("No attractions have valid coordinates to display.")
        else:
            center_lat = sum(item[1] for item in mapped_places) / len(mapped_places)
            center_lon = sum(item[2] for item in mapped_places) / len(mapped_places)

            attraction_map = folium.Map(
                location=[center_lat, center_lon],
                zoom_start=13,
                control_scale=True
            )

            # Cluster markers that share or are close to the same location.
            marker_cluster = MarkerCluster(
                name="Recommended attractions",
                options={
                    "spiderfyOnMaxZoom": True,
                    "showCoverageOnHover": False
                }
            ).add_to(attraction_map)

            warning_count = 0

            for place, latitude, longitude in mapped_places:
                has_warning = bool(place.get("coordinate_warning", False))
                if has_warning:
                    warning_count += 1

                name = html.escape(str(place.get("name", "Attraction")))
                category = html.escape(str(place.get("category", "Not specified")))
                warning_message = html.escape(
                    str(place.get("coordinate_warning_message") or "")
                )
                quality_score = html.escape(str(place.get("quality_score", "N/A")))
                distance = place.get("distance_meters")

                popup_content = (
                    f"<div style='min-width:210px'>"
                    f"<b>{name}</b><br>"
                    f"<b>Category:</b> {category}<br>"
                    f"<b>Quality score:</b> {quality_score}/15<br>"
                    f"<b>Coordinates:</b> {latitude:.6f}, {longitude:.6f}"
                )

                if distance is not None:
                    popup_content += (
                        f"<br><b>Distance from destination centre:</b> "
                        f"{float(distance):,.0f} m"
                    )

                if has_warning:
                    popup_content += (
                        "<br><br><span style='color:#c2410c;'><b>"
                        "⚠ Shared coordinates</b></span>"
                    )
                    if warning_message:
                        popup_content += f"<br>{warning_message}"

                popup_content += "</div>"

                folium.Marker(
                    location=[latitude, longitude],
                    tooltip=(
                        f"⚠ {name} — shared coordinates"
                        if has_warning else name
                    ),
                    popup=folium.Popup(popup_content, max_width=350),
                    icon=folium.Icon(
                        color="orange" if has_warning else "blue",
                        icon="warning-sign" if has_warning else "info-sign",
                        prefix="glyphicon"
                    )
                ).add_to(marker_cluster)

            # Fit the map to include every displayed attraction.
            latitudes = [item[1] for item in mapped_places]
            longitudes = [item[2] for item in mapped_places]
            if len(mapped_places) > 1:
                attraction_map.fit_bounds([
                    [min(latitudes), min(longitudes)],
                    [max(latitudes), max(longitudes)]
                ])

            st.markdown(
                """
                <div style='display:flex;gap:18px;flex-wrap:wrap;margin:4px 0 12px 0;'>
                    <span>🔵 <b>Regular attraction</b></span>
                    <span>🟠 <b>Shared-coordinate warning</b></span>
                </div>
                """,
                unsafe_allow_html=True
            )

            st_folium(
                attraction_map,
                width=1200,
                height=560,
                key="tripmate_attraction_map"
            )

            if warning_count:
                st.warning(
                    f"{warning_count} attraction marker(s) have shared-coordinate "
                    "warnings. Markers at the same location are grouped; zoom in "
                    "or click the cluster to inspect individual markers."
                )
            else:
                st.success("No shared-coordinate warnings were found for these attractions.")

            st.caption(
                "Map displays discovered attraction locations, not a verified "
                "driving route. Shared-coordinate warnings mean source coordinates "
                "may overlap; they are not independently verified."
            )

    st.divider()

    # -------------------------------------------------
    # BUDGET BREAKDOWN
    # -------------------------------------------------

    st.header("💰 Estimated Trip Budget")

    if budget_data:

        total = budget_data.get("total_budget", 0)
        per_person = budget_data.get("per_person", 0)

        b1, b2, b3 = st.columns(3)

        b1.metric(
            "Estimated Total",
            f"₹{total:,.0f}"
        )

        b2.metric(
            "Per Person",
            f"₹{per_person:,.2f}"
        )

        b3.metric(
            "Your Budget",
            f"₹{trip_budget:,.0f}"
        )

        st.markdown("### Expense Breakdown")

        expenses = {
            "Accommodation": budget_data.get("accommodation", 0),
            "Food": budget_data.get("food", 0),
            "Local Transport": budget_data.get("local_transport", 0),
            "Intercity Transport": budget_data.get("intercity_transport", 0),
            "Attractions": budget_data.get("attractions", 0)
        }

        expense_col, chart_col = st.columns([1, 1])

        with expense_col:

            for expense, amount in expenses.items():

                st.write(
                    f"**{expense}:** ₹{amount:,.0f}"
                )

        with chart_col:

            st.bar_chart(expenses)

        # Budget comparison only when estimate is complete
        if result.get("status") == "budget_review_completed":

            difference = trip_budget - total

            if difference >= 0:

                st.success(
                    f"Your estimated trip is within budget. "
                    f"You have ₹{difference:,.0f} remaining."
                )

            else:

                st.warning(
                    f"Your trip exceeds the budget by "
                    f"₹{abs(difference):,.0f}."
                )

        else:

            st.warning(
                "This budget estimate is incomplete. "
                "Unavailable transport fares are excluded."
            )

        st.caption(
            "All budget components are illustrative estimates, "
            "not confirmed hotel, ticket or transport prices."
        )

    else:

        st.warning("Budget breakdown is unavailable.")

    st.divider()

    # -------------------------------------------------
    # AI BUDGET ADVISOR
    # -------------------------------------------------

    st.header("🤖 AI Budget Advisor")

    st.markdown(
        result.get(
            "budget_review",
            "AI budget review is unavailable."
        )
    )

    st.divider()

    # -------------------------------------------------
    # WARNINGS
    # -------------------------------------------------

    warnings = result.get("warnings", [])

    if warnings:

        st.subheader("⚠️ Trip Planning Notes")

        for warning in warnings:

            st.warning(warning)

    # -------------------------------------------------
    # FINAL STATUS
    # -------------------------------------------------

    st.caption(
        f"TripMate workflow status: "
        f"{result.get('status', 'Unknown')}"
    )

else:

    # -------------------------------------------------
    # INITIAL LANDING PAGE
    # -------------------------------------------------

    st.header("Welcome to TripMate AI! 🌍")

    st.write(
        "Your personal AI-powered travel planning assistant."
    )

    st.markdown("""
    ### What TripMate can do

    - 🌍 Research attractions based on your interests
    - 🤖 Generate personalized multi-day itineraries
    - 🚗 Estimate intercity transport costs
    - 💰 Calculate accommodation, food and local expenses
    - 📊 Review your budget using Gemini AI
    - 🗺️ Display recommended attractions on a map

    **Get started:** Enter your starting location, destination,
    travel preferences and budget in the sidebar, then click
    *Generate My Trip*.
    """)

    st.info(
        "TripMate currently provides illustrative cost estimates. "
        "Live bus, train and flight fares are not yet integrated."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown(
    "<div style='text-align:center; color:gray;'>"
    "✈️ TripMate AI | Multi-Agent Travel Itinerary Planner"
    "</div>",
    unsafe_allow_html=True
)
