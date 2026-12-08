# ✈️ TripMate AI – Agentic Travel Itinerary Planner

TripMate AI is an intelligent, multi-agent travel planning application that helps users plan personalized trips by discovering attractions, generating day-wise itineraries, estimating travel expenses, and reviewing budgets.

Built using Python, LangGraph, Gemini AI, and Streamlit, TripMate AI combines multiple specialized agents into a coordinated workflow to simplify travel planning.

## 🌟 Key Features

- **Destination Research:** Discovers tourist attractions using Photon and Wikipedia GeoSearch.
- **Attraction Classification:** Categorizes attractions into museums, religious sites, historical monuments, parks, and other categories.
- **AI-Powered Itinerary:** Generates personalized, multi-day travel schedules based on user interests.
- **Multi-Agent Architecture:** Coordinates destination research, itinerary planning, and budget review agents using LangGraph.
- **Route Estimation:** Uses OSRM to estimate distances and travel durations.
- **Transport Cost Estimation:** Provides illustrative intercity transport cost estimates.
- **Budget Planning:** Estimates accommodation, food, local transport, intercity transport, and attraction expenses.
- **AI Budget Advisor:** Reviews the estimated expenses and provides cost-saving suggestions.
- **Interactive Map:** Displays recommended attractions using Folium with markers and coordinate warnings.

## 🏗️ System Architecture

TripMate AI uses three specialized agents coordinated through a LangGraph workflow.

### 1. Destination Research Agent
- Identifies the destination and retrieves its geographical information.
- Discovers nearby attractions.
- Classifies attractions using Wikipedia category information.
- Uses Gemini to select relevant attractions based on user interests.

### 2. Itinerary Planning Agent
- Organizes selected attractions into a day-wise itinerary.
- Estimates distances between attractions using OSRM.
- Generates activity descriptions using Gemini.
- Arranges attractions into daily schedules.

### 3. Budget and Review Agent
- Calculates estimated travel expenses.
- Evaluates the estimated cost against the user's budget.
- Generates budget feedback and cost-saving suggestions.

### Workflow

User Input → Destination Research Agent → Itinerary Planning Agent → Budget and Review Agent → Final Travel Plan

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Agent Orchestration | LangGraph |
| AI Model | Google Gemini |
| LLM Integration | LangChain |
| Location Search | Photon API |
| Attraction Discovery | Wikipedia GeoSearch API |
| Routing | OSRM API |
| Interactive Maps | Folium |
| Environment Management | Conda |
| Configuration | Python Dotenv |

## 📂 Project Structure

```text
TripMate-AI/
│
├── agents/
│   ├── destination_agent.py
│   ├── itinerary_agent.py
│   ├── budget_agent.py
│   └── llm_client.py
│
├── tools/
│   ├── location_tool.py
│   ├── routing_tool.py
│   ├── budget_tool.py
│   └── transport_tool.py
│
├── workflow/
│   ├── graph.py
│   └── state.py
│
├── database/
│   └── logger.py
│
├── tests/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Tripti116/TripMate-AI.git
cd TripMate-AI
```

### 2. Create and Activate the Conda Environment

```bash
conda create -n tripmate python=3.13.18
conda activate tripmate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Obtain a Gemini API key from Google AI Studio.

**Important:** Never upload your `.env` file or expose your API key on GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🖥️ Application Workflow

1. Enter the starting location and destination.
2. Select the preferred transport mode.
3. Specify the number of travel days and travellers.
4. Set the total travel budget.
5. Select travel interests such as history, architecture, nature, or culture.
6. Generate the personalized travel plan.
7. Explore the itinerary, recommended attractions, interactive map, and budget analysis.

## 🧪 Testing

The project includes test scripts for validating individual components and the integrated workflow.

Examples:

```bash
python tests/test_workflow.py
python tests/test_attractions.py
python tests/test_paris_attractions.py
python tests/test_zurich_attractions.py
python tests/test_photon_matching.py
```

## ⚠️ Limitations

- Transport costs are illustrative estimates and not live market fares.
- Live bus, train, and flight fare integration is not currently available.
- OSRM provides routing estimates without live traffic information.
- Attraction discovery and geographical data depend on external APIs.
- Some attractions may share coordinates; the system identifies and flags unresolved duplicate-coordinate cases.
- AI-generated itineraries and descriptions may require manual verification.

## 🔮 Future Scope

- Integration of real-time hotel and transport prices.
- Weather-aware itinerary planning.
- User authentication and saved travel plans.
- Improved attraction validation and geographical accuracy.
- More advanced route optimization.
- Multilingual travel assistance.

## 👩‍💻 Project Information

**Project Name:** TripMate AI – Agentic Travel Itinerary Planner

**Domain:** Agentic AI / Travel Technology

**Core Technologies:** Python, LangGraph, Gemini AI, Streamlit

**Purpose:** To simplify personalized travel planning through coordinated AI agents.

---

*TripMate AI – Plan smarter, travel better!* ✈️