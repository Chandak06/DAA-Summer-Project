# Integration Notes

- The backend API lives in `backend/main.py`.
- The React frontend calls `http://localhost:8000` through `frontend/src/services/api.js`.
- The adaptive engine uses `engine/adaptive_engine.py`.
- Question generation uses `modules/question_generator.py`.
- AI fallbacks live in `modules/fallback_library.py`.
- Session and profile state are persisted as JSON files in `data/`.
