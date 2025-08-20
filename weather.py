import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("OPENWEATHERMAP_SECRET_KEY")
WEATHER_API_URL = os.environ.get("WEATHER_API_URL", "llama2")

def get_weather(location: str) -> str:
    params = {"q": location, "appid": API_KEY, "units": "metric"}
    try:
        response = requests.get(WEATHER_API_URL, params=params)
        data = response.json()
        if data.get("cod") == 200:
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            return f"The weather in {location} is {desc} with {temp}°C."
        else:
            return "Weather info can not be found"

            #return f"❌ Could not fetch weather for {location}. ({data.get('message', 'error')})"
        
    except Exception as e:
        return "Weather info can not be found"

def should_fetch_weather(intent, user_input, location):
    """Decide if we need real-time weather data or can use LLM knowledge"""
    
    # Weather-specific intents that need current data
    weather_intents = ['weather', 'travel_weather', 'activity_planning']
    
    # Keywords that suggest current weather need
    current_weather_keywords = [
        'current', 'now', 'today', 'tonight', 'tomorrow',
        'this week', 'right now', 'at the moment',
        'weather forecast', 'will it rain', 'temperature now'
    ]
    
    # Historical/general queries that don't need current data
    general_keywords = [
        'climate', 'generally', 'usually', 'typical',
        'whats it like', 'tell me about', 'describe'
    ]
    
    if not location:
        return False
        
    # Check if intent requires current weather
    if intent in weather_intents:
        return True
    
    # Check for current weather keywords
    user_lower = user_input.lower()
    if any(keyword in user_lower for keyword in current_weather_keywords):
        return True
        
    # Skip if it's clearly general/historical
    if any(keyword in user_lower for keyword in general_keywords):
        return False
        
    return False  # Default to LLM knowledge