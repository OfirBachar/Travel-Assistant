# Travel Assistant
A simple travel planning assistant powered by an LLM, designed to provide natural conversations for trip planning.

## Features
- Destination recommendations  
- Packing suggestions (with weather awareness via external API)  
- Local attractions  
- Maintains conversation context across turns  

## Setup & Run

1. **Install Ollama App** (required for the assistant to work):  
   - Download: [https://ollama.com/download](https://ollama.com/download)  
   - Open the app  
   - Run:  
     ```bash
     ollama pull llama2
     ollama list
     ```  
     Make sure `llama2` is installed.

2. **Create & activate virtual environment**  
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

4. **Create a .env file in the project root.**
   - Example:
      ```bash
      FLASK_SECRET_KEY=your-secret-key
      OPENWEATHERMAP_SECRET_KEY=your-weather-api-key
      LLAMA_MODEL="llama2"
      WEATHER_API_URL = "http://api.openweathermap.org/data/2.5/weather"
      ```

5. **Run the assistant**
   ```bash
   python app.py
   ```

6. **Deactivate virtual environment (when done)**
   ```bash
   deactive
   ```