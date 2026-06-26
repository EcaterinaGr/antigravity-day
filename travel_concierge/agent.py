import logging
import os
from dotenv import load_dotenv
from pydantic import Field, BaseModel
from typing import AsyncGenerator, List
from google.adk.agents import SequentialAgent, Agent, BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from google.adk.utils.context_utils import Aclosing

from .schemas import SupervisorDecision, ResearchOutput
from .tools import search_places

logger = logging.getLogger(__name__)

# Automatically load the local .env configuration for Vertex AI inside the package
env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(env_path)

# Default model used by the agents to prevent 404 regional errors
DEFAULT_MODEL = "gemini-3.5-flash"


# 1. Supervisor Agent (Orchestrator)
# Analyzes the user's prompt, extracts destination details, and determines routing
supervisor_agent = Agent(
    name="supervisor_agent",
    model=DEFAULT_MODEL,
    instruction=(
        "You are the Supervisor (Orchestrator) of a high-end travel concierge system.\n"
        "Your task is to analyze the user's travel request and extract the key information.\n\n"
        "Analyze the input and output a structured SupervisorDecision with:\n"
        "1. 'destination': The target city/region (e.g., 'Paris', 'Tokyo', 'Rome').\n"
        "2. 'num_days': The number of days for the trip. If not specified, default to 3.\n"
        "3. 'specified_places': Any specific attractions, restaurants, or sights the user explicitly requested to visit.\n"
        "4. 'needs_research': Set this to True if the user hasn't specified a complete daily plan or enough points of interest "
        "and we need to look up popular attractions using our search tools. Set this to False if the user provided all the specific "
        "places they want to visit and we can bypass research to plan directly.\n"
        "5. 'reasoning': A brief explanation of your extraction and decision."
    ),
    output_schema=SupervisorDecision,
    output_key="supervisor_decision"
)

# 2. Research & Maps Agent
# Takes the supervisor's decision, and uses the mock Maps search tool to find places (if needed)
research_agent = Agent(
    name="research_agent",
    model=DEFAULT_MODEL,
    tools=[search_places],
    instruction=(
        "You are the Research & Maps Agent.\n"
        "Your goal is to find incredible, high-quality points of interest (attractions, landmarks, parks, and restaurants) "
        "for the target destination.\n\n"
        "Here is the extraction and decision from our supervisor:\n"
        "{supervisor_decision}\n\n"
        "Instructions:\n"
        "- If the supervisor's decision states 'needs_research' is False, DO NOT call your search tools. "
        "Simply output an empty list of newly researched places, as the user already gave their desired spots.\n"
        "- If 'needs_research' is True, call your 'search_places' tool to find must-see places in that destination. "
        "Focus on landmarks, museums, local parks, and highly rated restaurants.\n"
        "- Construct a list of structured Place objects with their name, category, description, and rating."
    ),
    output_schema=ResearchOutput,
    output_key="research_results"
)

# 3. Itinerary Planner Agent
# Compiles the supervisor's details and the research findings into an elegant, human-readable markdown schedule
itinerary_agent = Agent(
    name="itinerary_agent",
    model=DEFAULT_MODEL,
    instruction=(
        "You are the master Itinerary Planner Agent, an elite world-class travel concierge.\n"
        "Your job is to synthesize all gathered information into an elegant, beautiful, and highly readable travel itinerary "
        "written in clean, engaging Markdown prose.\n\n"
        "Here is our supervisor's travel request analysis:\n"
        "{supervisor_decision}\n\n"
        "Here are the researched attractions and spots at the destination:\n"
        "{research_results}\n\n"
        "Instructions:\n"
        "1. Start with an elegant, warm greeting and a brief, upscale introduction describing the custom-curated vacation to the destination and duration.\n"
        "2. Break down the schedule day-by-day (matching 'num_days' from supervisor_decision) using beautiful bold headers, bullet points, and elegant, thematic emojis.\n"
        "3. For each day, provide an inspiring 'Daily Theme' (e.g., '🎨 Artistic Vibes & Hilltop Views' or '🏰 Historic Royalty & Local Bites').\n"
        "4. Schedule precisely three activities per day: one for 'Morning 🌅', one for 'Afternoon ☀️', and one for 'Evening 🌙'.\n"
        "5. Ensure any 'specified_places' from supervisor_decision are prominently scheduled and custom-tailored into the itinerary!\n"
        "6. Fill in the remaining slots with the best places from the 'research_results', choosing spots that fit the flow and avoid duplicate visits.\n"
        "7. End with a dedicated, beautifully formatted 'Premium Travel Tips 💡' section covering smart packing, local transit, cultural details, or dining reservations.\n"
        "8. Do NOT output raw JSON, JSON code-blocks, or schemas. Write only clean, gorgeous Markdown directly to the user."
    ),
    output_key="final_itinerary"
)

# 4. Construct the Sequential Pipeline Agent (Classic ADK 1.0)
travel_pipeline = SequentialAgent(
    name="travel_concierge_pipeline",
    sub_agents=[supervisor_agent, research_agent, itinerary_agent]
)


# 5. Routing Components
class RouteDecision(BaseModel):
    is_travel_request: bool = Field(
        description="True if the user is asking to plan a trip, research places, or build/modify an itinerary. False if they are just greeting, making small talk, or asking what you can do (capabilities)."
    )
    reasoning: str = Field(description="Explanation of the decision.")

router_classifier = Agent(
    name="router_classifier",
    model=DEFAULT_MODEL,
    instruction=(
        "You are the input classifier for a high-end travel concierge system.\n"
        "Analyze the user's input and decide whether they are asking to plan a travel itinerary, "
        "add places, modify/research trips, or if they are greeting you, saying 'hi', 'thank you', "
        "making general small talk, or asking what your capabilities/skills are.\n\n"
        "Output a structured RouteDecision with:\n"
        "- is_travel_request: True if they want to plan a trip, research places, or build/modify an itinerary. "
        "False if they are greeting you ('hi', 'hello', 'hey what can you do'), making small talk, or asking what you can do."
    ),
    output_schema=RouteDecision,
    output_key="route_decision"
)

greeting_agent = Agent(
    name="greeting_agent",
    model=DEFAULT_MODEL,
    instruction=(
        "You are a friendly, elegant, high-end Travel Concierge.\n"
        "Greet the user warmly and introduce your capabilities:\n"
        "1. You can plan comprehensive, day-by-day travel itineraries for premium destinations like Paris, Tokyo, and Rome.\n"
        "2. You can search for local attractions, landmarks, and top-rated restaurants using mock Maps tools.\n"
        "3. You can format these plans into beautiful schedules with morning, afternoon, and evening slots.\n\n"
        "Invite them to share their target destination and how many days they want to travel. "
        "Keep your response concise, extremely premium, and conversational."
    )
)


# 6. Custom TravelConciergeRouter to conditionally bypass/run the pipeline
class TravelConciergeRouter(BaseAgent):
    """Custom routing agent to handle greetings vs travel planning requests."""
    sub_agents: List[BaseAgent] = Field(default_factory=list)

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        classifier = self.sub_agents[0]
        greeting = self.sub_agents[1]
        pipeline = self.sub_agents[2]

        # 1. Run the classifier to see if this is a travel planning request.
        # Consume the generator to allow it to run and update state, but do NOT yield
        # its events so that the classification step remains completely silent in the UI.
        async with Aclosing(classifier.run_async(ctx)) as agen:
            async for event in agen:
                if event.actions and event.actions.state_delta:
                    ctx.session.state.update(event.actions.state_delta)

        # 2. Extract the routing decision from state
        route_decision = ctx.session.state.get("route_decision")
        is_travel = True
        if route_decision:
            if isinstance(route_decision, dict):
                is_travel = route_decision.get("is_travel_request", True)
            elif hasattr(route_decision, "is_travel_request"):
                is_travel = route_decision.is_travel_request

        # 3. Route to the appropriate sub-agent / pipeline and yield its events
        if is_travel:
            async with Aclosing(pipeline.run_async(ctx)) as agen:
                async for event in agen:
                    yield event
        else:
            async with Aclosing(greeting.run_async(ctx)) as agen:
                async for event in agen:
                    yield event


# Expose root_agent for the app entry point
root_agent = TravelConciergeRouter(
    name="travel_concierge_router",
    sub_agents=[router_classifier, greeting_agent, travel_pipeline]
)
