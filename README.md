# Travel Assistant
A simple travel planning assistant powered by an LLM.

## Features
- Destination recommendations
- Packing suggestions (with weather awareness, once API added)
- Local attractions
- Maintains conversation context

## How to run
1. Install Ollama App (required for the assistant to work):
   - Download from: https://ollama.com/download
   - Install and open the app.
   - run 'ollama pull llama2'
   - Make sure `llama2` is installed by running 'ollama list'.

1. Create a virtual environment:
   python3 -m venv venv
   
2. Activate the virtual environment:
   source venv/bin/activate

3. Install dependencies:
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm

4. Run the assistant:
   python app.py

## Deactivate the virtual environment (when done)
   deactivate