from typing import Dict, Optional

class FallbackResponses:
    """Safe fallback responses for various error scenarios"""
    
    @staticmethod
    def get_fallback_response(error_type: str, context: Dict = None) -> str:
        """Get appropriate fallback response for error type"""
        
        location = context.get('location', 'that location') if context else 'that location'
        
        fallbacks = {
            'weather_data_claimed_without_api': 
                f"I'm having trouble getting current weather data for {location}. "
                f"You might want to check a weather app or website for the most up-to-date information.",
            
            'impossible_temperature':
                f"I don't have reliable temperature data for {location} right now. "
                f"For accurate weather information, I'd recommend checking a current weather service.",
            
            'weather_impossible_location':
                f"I can only provide weather information for locations on Earth. "
                f"If you're asking about a place on Earth, could you be more specific?",
            
            'location_inconsistency':
                f"I want to make sure I'm giving you information for the right location. "
                f"Are you asking about {location} or somewhere else?",
            
            'low_confidence':
                "I'm not entirely confident in my response to that question. "
                "Could you provide more details or rephrase your request?",
            
            'api_failure_general':
                f"I'm experiencing some technical difficulties getting current data for {location}. "
                f"For the most accurate information, please check current sources directly.",
            
            'intent_unclear':
                "I want to make sure I understand what you're looking for. "
                "Could you rephrase your question or provide more details?"
        }
        
        return fallbacks.get(error_type, 
            "I'm having trouble with that request. Could you try rephrasing it?")
    
    @staticmethod
    def get_educational_response(topic: str) -> Optional[str]:
        """Get educational responses for impossible requests"""
        
        educational = {
            'space_weather': 
                "Weather as we know it only exists on planets with atmospheres like Earth. "
                "Other planets have very different conditions - extreme temperatures, "
                "radiation, and no breathable air.",
            
            'fictional_locations':
                "I can only provide real weather data for actual locations on Earth. "
                "For fictional places, I'd be happy to discuss the climate described in stories!",
        }
        
        return educational.get(topic)