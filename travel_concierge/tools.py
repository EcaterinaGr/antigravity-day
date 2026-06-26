import logging
from typing import List, Dict, Any

# Configure logging
logger = logging.getLogger(__name__)

# Mock database of points of interest for popular destinations
MOCK_PLACES_DB: Dict[str, List[Dict[str, Any]]] = {
    "tokyo": [
        {
            "name": "Senso-ji Temple",
            "category": "Landmark",
            "description": "Tokyo's oldest and most iconic Buddhist temple in Asakusa, featuring the famous Kaminarimon Gate.",
            "rating": 4.7
        },
        {
            "name": "Shibuya Crossing & Hachiko Statue",
            "category": "Landmark",
            "description": "The world's busiest pedestrian intersection, right next to the loyal dog Hachiko statue.",
            "rating": 4.5
        },
        {
            "name": "teamLab Planets TOKYO",
            "category": "Museum",
            "description": "An incredibly popular, immersive, and sensory digital art museum where you walk through water.",
            "rating": 4.8
        },
        {
            "name": "Shinjuku Gyoen National Garden",
            "category": "Park",
            "description": "A massive, peaceful national garden blending French, English, and Japanese traditional landscape styles.",
            "rating": 4.6
        },
        {
            "name": "Meiji Jingu Shrine",
            "category": "Landmark",
            "description": "A tranquil shrine dedicated to the deified spirits of Emperor Meiji and his consort, nestled in a dense forest.",
            "rating": 4.6
        },
        {
            "name": "Ichiran Ramen Shibuya",
            "category": "Restaurant",
            "description": "The famous individual-booth dining concept specializing in perfectly customized Tonkotsu (pork bone) ramen.",
            "rating": 4.5
        }
    ],
    "paris": [
        {
            "name": "Eiffel Tower",
            "category": "Landmark",
            "description": "The iconic 19th-century iron tower on the Champ de Mars, offering panoramic views of the entire city.",
            "rating": 4.7
        },
        {
            "name": "Louvre Museum",
            "category": "Museum",
            "description": "The world's largest and most famous art museum, home to the Mona Lisa and Venus de Milo.",
            "rating": 4.8
        },
        {
            "name": "Arc de Triomphe & Champs-Élysées",
            "category": "Landmark",
            "description": "A monumental triumphal arch at the western end of the world-renowned Champs-Élysées avenue.",
            "rating": 4.6
        },
        {
            "name": "Jardin du Luxembourg",
            "category": "Park",
            "description": "A peaceful, beautiful 17th-century palace garden filled with fountains, tree-lined promenades, and tennis courts.",
            "rating": 4.6
        },
        {
            "name": "Sainte-Chapelle",
            "category": "Landmark",
            "description": "A stunning 13th-century Gothic royal chapel famed for its breathtaking and towering stained glass windows.",
            "rating": 4.8
        },
        {
            "name": "Le Comptoir de La Gastronomie",
            "category": "Restaurant",
            "description": "A highly rated French bistro and gourmet deli known for exceptional foie gras, duck breast, and traditional escargot.",
            "rating": 4.5
        }
    ],
    "rome": [
        {
            "name": "Colosseum",
            "category": "Landmark",
            "description": "The colossal, ancient stone amphitheater built under the Roman Empire, once used for gladiatorial combat.",
            "rating": 4.8
        },
        {
            "name": "Trevi Fountain",
            "category": "Landmark",
            "description": "A stunning, world-famous baroque fountain carved from travertine stone. Toss in a coin to ensure a return to Rome!",
            "rating": 4.7
        },
        {
            "name": "Vatican Museums & Sistine Chapel",
            "category": "Museum",
            "description": "Renowned museums showcasing centuries of classical sculptures and the legendary Sistine Chapel ceiling painted by Michelangelo.",
            "rating": 4.8
        },
        {
            "name": "Pantheon",
            "category": "Landmark",
            "description": "A majestic ancient Roman temple with a remarkably preserved, massive unreinforced concrete dome and open oculus.",
            "rating": 4.7
        },
        {
            "name": "Villa Borghese",
            "category": "Park",
            "description": "Lush landscape gardens in Rome containing a lake, temples, walking trails, and the Galleria Borghese art collection.",
            "rating": 4.6
        },
        {
            "name": "Da Enzo al 29",
            "category": "Restaurant",
            "description": "A traditional, rustic trattoria located in Trastevere, famous for authentic Roman pasta like Carbonara and Cacio e Pepe.",
            "rating": 4.5
        }
    ]
}

def search_places(destination: str, query: str = "attractions") -> List[Dict[str, Any]]:
    """Mock Google Maps search tool to find places, sights, and points of interest for a destination.
    
    Args:
        destination: The name of the city or region to search (e.g., 'Paris', 'Tokyo', 'Rome').
        query: What to search for (e.g., 'landmarks', 'museums', 'restaurants', 'parks'). Defaults to 'attractions'.
        
    Returns:
        A list of dictionaries representing discovered places with fields: name, category, description, rating.
    """
    logger.info(f"Mock Maps MCP search_places called for destination: {destination} with query: {query}")
    
    clean_dest = str(destination).strip().lower()
    
    # If we have a direct match in our curated database, return those places
    if clean_dest in MOCK_PLACES_DB:
        return MOCK_PLACES_DB[clean_dest]
        
    # Check for substring match (e.g. "paris, france" -> "paris")
    for key, places in MOCK_PLACES_DB.items():
        if key in clean_dest:
            return places
            
    # Dynamic fallback generator for any un-curated destinations
    capitalized_dest = destination.title()
    return [
        {
            "name": f"Great {capitalized_dest} Central Square",
            "category": "Landmark",
            "description": f"The vibrant historic square in the heart of {capitalized_dest}, perfect for architecture-gazing and people-watching.",
            "rating": 4.6
        },
        {
            "name": f"{capitalized_dest} National Art Gallery",
            "category": "Museum",
            "description": f"The region's primary museum displaying historic and contemporary works celebrating {capitalized_dest} culture.",
            "rating": 4.5
        },
        {
            "name": f"{capitalized_dest} Memorial Gardens",
            "category": "Park",
            "description": f"A expansive, beautifully landscaped green escape featuring local botanical flora and walking trails.",
            "rating": 4.4
        },
        {
            "name": f"Chez {capitalized_dest} Traditional Bistro",
            "category": "Restaurant",
            "description": f"A highly-recommended local eatery specializing in authentic dishes and culinary delicacies native to the {capitalized_dest} region.",
            "rating": 4.5
        }
    ]

# ==============================================================================
# HOW TO CONVERT THIS TO A REAL MAPS MCP TOOLSET IN PRODUCTION:
# ==============================================================================
# In production, instead of importing 'search_places' from tools.py, you would
# configure ADK's McpToolset inside agent.py to connect to a running Maps MCP server.
#
# Example connection setup:
#
# from google.adk.tools.mcp_tool import McpToolset
# from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
# from mcp import StdioServerParameters
#
# real_maps_mcp_tool = McpToolset(
#     connection_params=StdioConnectionParams(
#         server_params=StdioServerParameters(
#             command="npx",
#             args=[
#                 "-y", 
#                 "@modelcontextprotocol/server-google-maps"
#             ],
#             env={
#                 "GOOGLE_MAPS_API_KEY": "YOUR_API_KEY_HERE"
#             }
#         )
#     ),
#     tool_filter=["search_places", "get_place_details"] # Optional
# )
# ==============================================================================
