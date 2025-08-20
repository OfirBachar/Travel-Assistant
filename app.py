import ollama
import os
import logging
from flask import Flask, request, jsonify, render_template, session
from dotenv import load_dotenv
import intent_detector
from conversation import Conversation
from prompts import INTENT_PROMPTS, GENERAL_PROMPT
from weather import get_weather, should_fetch_weather
from response_validator import ResponseValidator
from fallback_responses import FallbackResponses

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-fallback-secret")
MODEL_NAME = os.environ.get("OLLAMA_MODEL", "llama2")
validator = ResponseValidator()
fallback_generator = FallbackResponses()

def extract_ollama_sdk_reply(res) -> str:
    """Extract reply text safely from an Ollama response."""
    if isinstance(res, dict):
        return res.get("message", {}).get("content") or res.get("response", "") or ""
    msg = getattr(res, "message", None)
    if isinstance(msg, dict):
        return msg.get("content", "") or ""
    return getattr(msg, "content", "") or getattr(res, "response", "") or ""

def get_convo():
    """Restore a Conversation object from the session (history and context) or create a new one."""
    convo = Conversation()
    if "history" in session:
        convo.history = session["history"]
    if "context" in session:
        convo.context = session["context"]
    return convo

def save_convo(convo: Conversation):
    """Save the conversation's history and context into the user session for persistence."""
    session["history"] = convo.get_history()
    session["context"] = convo.get_context()

@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_input = (data.get("message") or "").strip()
    if not user_input:
        return jsonify({"error": "message is required"}), 400

    convo = get_convo()
    convo.add_message("user", user_input)

    current_location = convo.get_current_location()

    intent_result = intent_detector.detect_intent_and_location(user_input, current_location)
    prompt_key = intent_result.get("prompt", "general")
    location = intent_result.get("location")
    location_changed = intent_result.get("location_changed", False)
    
    # Update conversation location if changed
    if location_changed and location:
        convo.update_location(location)
        logging.info(f"Location updated to: {location}")

    # Optional external data
    weather_info = None
    if location and should_fetch_weather(prompt_key, user_input, location):
        try:
            weather_info = get_weather(location)
            logging.info(f"Fetched current weather for {location}")
        except Exception as e:
            logging.warning(f"Weather fetch failed for {location}: {e}")
            weather_info = None
    else:
        if location:
            logging.info(f"Using LLM knowledge for {location} (no current weather needed)")

    prompt_tpl = INTENT_PROMPTS.get(prompt_key, GENERAL_PROMPT)

    location_context = ""
    if location:
        location_context = f"Current destination: {location}. "
        if not location_changed and current_location:
            location_context += "Continue with this location unless user specifies a new one. "
    
    try:
        system_prompt = prompt_tpl.format(
            weather_info=weather_info or "",
            location_context=location_context or ""
        )
    except KeyError:
        system_prompt = prompt_tpl
    
    convo.set_system_prompt(system_prompt)

    res = ollama.chat(model=MODEL_NAME, messages=convo.get_history())
    reply_text = extract_ollama_sdk_reply(res)

    validation_context = {
        'intent': prompt_key,
        'location': location,
        'user_input': user_input
    }
    
    validation_result = validator.validate_response(
        reply_text, 
        validation_context, 
        external_data_success=(weather_info is not None)
    )
    
    # Handle validation issues
    final_response = reply_text
    if validation_result['requires_fallback']:
        logging.warning(f"Response validation failed: {validation_result['issues']}")
        
        # Choose appropriate fallback
        primary_issue = validation_result['issues'][0] if validation_result['issues'] else 'low_confidence'
        final_response = fallback_generator.get_fallback_response(
            primary_issue, 
            validation_context
        )

    convo.add_message("assistant", reply_text)
    save_convo(convo)

    return jsonify({
        "reply": final_response,
        "intent": prompt_key,
        "location": location,
        "weather_fetched": weather_info is not None,
        "confidence": validation_result['confidence'],
        "validation_issues": validation_result['issues'] if validation_result['issues'] else None,
        "turns": len(convo.get_history())
    })

@app.route("/api/reset", methods=["POST"])
def reset():
    session.pop("history", None)
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)