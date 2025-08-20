import spacy
from typing import Dict
import logging

INTENT_KEYWORDS = {
    "destination": ["where"],
    "packing": ["packing", "pack", "what to pack", "bag", "suitcase"],
    "local_attractions": ["things to do", "attractions", "places", "tour", "sightseeing"]
}

nlp = spacy.load("en_core_web_sm")

def detect_intent_and_location(user_input: str, current_location: str = None) -> Dict:
    """
    Detect intent and location, considering conversation context
    """
    if not user_input:
        return {"prompt": "general", "location": current_location, "location_changed": False}
    
    location = None
    prompt = "general"
    text = user_input.lower().strip()
    location_changed = False

    if nlp:
        try:
            doc = nlp(text)
            for ent in doc.ents:
                if ent.label_ in ["GPE", "LOC", "FAC"]:
                    detected_location = ent.text.title()
                    
                    if _is_destination_mention(text, ent.text.lower()):
                        location = detected_location
                        location_changed = True
                        break
        except Exception as e:
            logging.warning(f"NLP processing failed: {e}")
    
    if not location:
        location = current_location
    
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(word in text for word in keywords):
            prompt = intent
            break
    
    return {
        "prompt": prompt, 
        "location": location, 
        "location_changed": location_changed
    }

def _is_destination_mention(text: str, location: str) -> bool:
    """
    Determine if location mention indicates a new destination vs. just reference
    """
    # Keywords that suggest new destination
    new_destination_patterns = [
        f"going to {location}",
        f"traveling to {location}",
        f"visit {location}",
        f"trip to {location}",
        f"in {location}",  # "what to pack in paris"
        f"for {location}", # "attractions for tokyo"
    ]
    
    # Keywords that suggest just reference (don't change location)
    reference_patterns = [
        f"like {location}",
        f"similar to {location}",
        f"instead of {location}",
        f"compared to {location}"
    ]
    
    # Check reference patterns first (higher priority)
    if any(pattern in text for pattern in reference_patterns):
        return False
    
    # Check new destination patterns
    if any(pattern in text for pattern in new_destination_patterns):
        return True
    
    # If location is mentioned with travel-related verbs, consider it new
    travel_verbs = ["go", "travel", "visit", "fly", "drive", "explore"]
    words = text.split()
    location_index = -1
    
    for i, word in enumerate(words):
        if location.lower() in word.lower():
            location_index = i
            break
    
    if location_index > 0:
        # Check words around location mention
        context_words = words[max(0, location_index-2):location_index+3]
        if any(verb in " ".join(context_words) for verb in travel_verbs):
            return True
    
    return False