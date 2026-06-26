from pydantic import BaseModel, Field
from typing import List

class SupervisorDecision(BaseModel):
    """Extracted travel criteria and workflow routing decision."""
    destination: str = Field(description="The extracted target destination (city or region).")
    num_days: int = Field(default=3, description="The duration of the trip in days.")
    specified_places: List[str] = Field(
        default_factory=list,
        description="Any specific sights or places explicitly mentioned by the user."
    )
    needs_research: bool = Field(
        default=True,
        description="True if the user didn't provide enough specific places and we need to research attractions. False if the user provided specific spots and we can skip research."
    )
    reasoning: str = Field(description="The supervisor's reasoning for this routing and extraction decision.")

class Place(BaseModel):
    """Details about a recommended point of interest."""
    name: str = Field(description="Name of the place or attraction.")
    category: str = Field(description="Category of the spot, e.g., Landmark, Museum, Restaurant, Park.")
    description: str = Field(description="A brief description of what to do there.")
    rating: float = Field(default=4.5, description="The average review rating on Google Maps.")

class ResearchOutput(BaseModel):
    """The structured result of the Research & Maps Agent's discovery."""
    destination: str = Field(description="The destination where research was performed.")
    places: List[Place] = Field(description="The list of points of interest found in the destination.")

class Activity(BaseModel):
    """An individual activity scheduled for a specific time of day."""
    time_of_day: str = Field(description="Time of day, e.g., 'Morning', 'Afternoon', 'Evening'.")
    place_name: str = Field(description="Name of the place to visit.")
    activity_description: str = Field(description="Description of what to do at this place.")

class DayItinerary(BaseModel):
    """A single day's structured schedule."""
    day_number: int = Field(description="The day number, e.g., 1, 2, 3.")
    theme: str = Field(description="The main theme of this day, e.g., 'Historic Paris' or 'Art & Museums'.")
    activities: List[Activity] = Field(description="List of activities for the day.")

class ItineraryOutput(BaseModel):
    """The final completed travel itinerary structured by days."""
    destination: str = Field(description="The target destination.")
    num_days: int = Field(description="The number of days in the itinerary.")
    days: List[DayItinerary] = Field(description="The structured itinerary details for each day.")
    travel_tips: str = Field(description="Local travel, safety, or logistics tips for the destination.")
