# Run Instructions

## Backend
1. Open a terminal in the project root.
2. Install Python dependencies: `pip install fastapi uvicorn pydantic`.
3. Start the API: `uvicorn backend.main:app --reload --port 8000`.

## Frontend
1. Open a second terminal in `frontend/`.
2. Install Node dependencies: `npm install`.
3. Start the React app: `npm run dev`.

## Local AI
1. Install Ollama locally.
2. Pull the model: `ollama pull gemma3:1b-it-qat`.
3. Set `OLLAMA_MODEL=gemma3:1b-it-qat` if needed.
4. Optionally set `GEMINI_API_KEY` to enable Gemini fallback in the AI client.
