import re
from typing import List, Dict, Any, Optional

class ResponseValidator:
    """Validates LLM responses for common hallucination patterns"""

    def __init__(self):
        self.weather_keywords = ['temperature', 'weather', 'forecast', 'rain', 'sunny', 'cloudy']
        self.impossible_temps = (-100, 150)
        
    def validate_response(self, response: str, context: Dict[str, Any], 
                         external_data_success: bool = True) -> Dict[str, Any]:
        """Main validation method"""
        issues = []
        confidence = 1.0
        
        # Weather data validation
        if context.get('intent') in ['weather', 'weather_current']:
            weather_issues = self._validate_weather_response(
                response, external_data_success, context.get('location')
            )
            issues.extend(weather_issues)
        
        # Location consistency check
        location_issues = self._validate_location_consistency(response, context)
        issues.extend(location_issues)
        
        # Calculate confidence score
        confidence = self._calculate_confidence(response, external_data_success, issues)
        
        return {
            'is_valid': len(issues) == 0,
            'issues': issues,
            'confidence': confidence,
            'requires_fallback': confidence < 0.5 or len(issues) > 0
        }
    
    def _validate_weather_response(self, response: str, api_success: bool, 
                                 location: Optional[str]) -> List[str]:
        """Validate weather-related responses"""
        issues = []
        
        # Check if claiming weather data without API success
        if not api_success and any(kw in response.lower() for kw in self.weather_keywords):
            if any(phrase in response.lower() for phrase in ['currently', 'now', 'today']):
                issues.append('weather_data_claimed_without_api')
        
        # Check for impossible temperatures
        temp_matches = re.findall(r'(-?\d+)°?\s*[CF]', response)
        for temp_str in temp_matches:
            temp = int(temp_str)
            if temp < self.impossible_temps[0] or temp > self.impossible_temps[1]:
                issues.append('impossible_temperature')
        
        # Check for weather on non-Earth locations
        space_locations = ['mars', 'moon', 'jupiter', 'saturn', 'mercury', 'venus']
        if location and location.lower() in space_locations:
            if any(kw in response.lower() for kw in self.weather_keywords):
                issues.append('weather_impossible_location')
        
        return issues
    
    def _validate_location_consistency(self, response: str, context: Dict[str, Any]) -> List[str]:
        """Check location consistency with conversation context"""
        issues = []
        
        current_location = context.get('location', '').lower()
        if not current_location:
            return issues
        
        # Simple location extraction (you might want to use NLP for this)
        mentioned_locations = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', response)
        location_words = [loc.lower() for loc in mentioned_locations if len(loc) > 3]
        
        if location_words and current_location not in ' '.join(location_words):
            # Check if it's a reasonable variation (London vs UK, etc.)
            if not self._is_location_variation(current_location, location_words):
                issues.append('location_inconsistency')
        
        return issues
    
    def _calculate_confidence(self, response: str, api_success: bool, issues: List[str]) -> float:
        """Calculate confidence score for the response"""
        confidence = 1.0
        
        # Penalize for issues
        confidence -= len(issues) * 0.3
        
        # Penalize if claiming specific data without API success
        if not api_success:
            specific_claims = ['temperature', 'humidity', 'forecast', 'currently']
            if any(claim in response.lower() for claim in specific_claims):
                confidence *= 0.4
        
        # Reward hedging language
        hedge_words = ['might', 'could', 'possibly', 'generally', 'typically', 'usually']
        if any(word in response.lower() for word in hedge_words):
            confidence *= 1.1
        
        # Penalize overconfident language
        overconfident = ['definitely', 'certainly', 'absolutely', 'guaranteed']
        if any(word in response.lower() for word in overconfident):
            confidence *= 0.8
        
        return max(0.0, min(confidence, 1.0))
    
    def _is_location_variation(self, current: str, mentioned: List[str]) -> bool:
        """Check if mentioned locations are reasonable variations of current location"""
        # Simple implementation - you might want to use a geography API
        variations = {
            'london': ['uk', 'england', 'britain'],
            'paris': ['france'],
            'tokyo': ['japan'],
            'new york': ['nyc', 'ny', 'usa'],
        }
        
        return any(var in mentioned for var in variations.get(current, []))