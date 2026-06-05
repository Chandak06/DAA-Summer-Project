from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analytics import build_progress_report
from confidence_tracker import ConfidenceTracker
from engine import AdaptiveLearningEngine, mastery_snapshot
from knowledge_graph import build_knowledge_graph
from modules.adaptive_explanation_generator import get_adaptive_explanation
from modules.example_generator import get_example
from modules.explanation_generator import get_explanation
from modules.hint_generator import get_hint
from modules.question_generator import generate_question
from modules.wrong_answer_explainer import explain_wrong_answer
from student_profile import StudentProfile
from utils import load_questions, load_topic_hierarchy, normalize_text
from backend.storage import LocalJSONStore


app = FastAPI(title="Adaptive AI Learning Assistant", version="1.0.0")
store = LocalJSONStore()
questions = load_questions()
knowledge_graph = build_knowledge_graph(questions)
loaded_hierarchy = load_topic_hierarchy()

sessions: Dict[str, Dict[str, Any]] = store.load("sessions.json", {})
profiles: Dict[str, Dict[str, Any]] = store.load("student_profiles.json", {})
confidence_tracker = ConfidenceTracker()


class StartSessionRequest(BaseModel):
    student_name: str = Field(..., min_length=1)
    topic: Optional[str] = None


class AnswerRequest(BaseModel):
    session_id: str
    answer: str
    confidence_level: str = Field(..., description="Low, Medium, or High")
    used_hint: bool = False


class GenerateQuestionRequest(BaseModel):
    topic: str
    level: str = "understanding"
    difficulty: str = "medium"


class EvaluateRequest(BaseModel):
    question: Dict[str, Any]
    answer: str


class SessionState(BaseModel):
    session_id: str
    student_name: str
    topic: Optional[str]
    current_question: Dict[str, Any]
    history: List[Dict[str, Any]]


class QuestionPayload(BaseModel):
    topic: str
    question: str
    answer: str
    hint: str
    explanation: str
    level: str
    difficulty: str
    confidence_level: str = "Medium"
    option_a: Optional[str] = ""
    option_b: Optional[str] = ""
    option_c: Optional[str] = ""
    option_d: Optional[str] = ""
    correct_option: Optional[str] = ""


class GeneratedQuestionResponse(BaseModel):
    topic: str
    level: str
    difficulty: str
    question: str
    answer: str
    hint: str
    explanation: str
    raw_response: Optional[str] = None


class NextQuestionRequest(BaseModel):
    session_id: str


@app.get("/health")
def health():
    return {"status": "ok", "questions_loaded": len(questions), "topics": len(loaded_hierarchy.get("subjects", []))}


@app.get("/topics")
def topics():
    return loaded_hierarchy


@app.post("/session/start")
def start_session(payload: StartSessionRequest):
    session_id = str(uuid4())
    engine = AdaptiveLearningEngine(questions, subject=payload.topic)
    profile = StudentProfile(student_id=session_id)
    question = engine.select_next_question()
    if not question:
        raise HTTPException(status_code=404, detail="No questions available")

    sessions[session_id] = {
        "session_id": session_id,
        "student_name": payload.student_name,
        "topic": payload.topic,
        "engine_history": [],
        "current_question": question,
        "created_at": time.time(),
        "question_start_time": time.time(),
        "knowledge_graph": knowledge_graph,
        "mastery_state": mastery_snapshot(engine.mastery_tracker.mastery_state),
    }
    profiles[session_id] = profile.snapshot()
    store.save("sessions.json", sessions)
    store.save("student_profiles.json", profiles)

    return {
        "session_id": session_id,
        "student_name": payload.student_name,
        "topic": payload.topic,
        "current_question": question,
        "recommended_topics": [item["name"] for item in loaded_hierarchy.get("subjects", [{}])[0].get("topics", [])] if loaded_hierarchy.get("subjects") else [],
    }


@app.post("/session/next")
def next_question(payload: NextQuestionRequest):
    session = sessions.get(payload.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    engine = AdaptiveLearningEngine(questions, subject=session.get("topic"))
    engine.history = session.get("engine_history", [])
    question = engine.select_next_question(reference_question=session.get("current_question"))
    if not question:
        raise HTTPException(status_code=404, detail="No next question available")

    session["current_question"] = question
    store.save("sessions.json", sessions)
    return {"session_id": payload.session_id, "current_question": question}


@app.post("/answer/evaluate")
def evaluate_answer(payload: EvaluateRequest):
    engine = AdaptiveLearningEngine(questions)
    evaluation = engine.evaluate_attempt(payload.question, payload.answer)
    return evaluation


@app.post("/session/answer")
def submit_answer(payload: AnswerRequest):
    session = sessions.get(payload.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    engine = AdaptiveLearningEngine(questions, subject=session.get("topic"))
    engine.history = session.get("engine_history", [])
    current_question = session.get("current_question")
    if not current_question:
        raise HTTPException(status_code=400, detail="Current question missing")

    start_time = session.get("question_start_time", time.time())
    time_taken = max(time.time() - float(start_time), 0.1)
    evaluation = engine.evaluate_attempt(current_question, payload.answer)
    result = engine.process_attempt(current_question, evaluation["correct"], time_taken, used_hint=payload.used_hint)

    engine.history = list(engine.history)
    session["engine_history"] = engine.history
    session["current_question"] = engine.select_next_question(reference_question=current_question, weak_topics=result["mastery"].get("weak_topics", [])) or current_question
    session["question_start_time"] = time.time()

    profiles[payload.session_id] = result["profile"]
    confidence_tracker.add(current_question.get("topic", "General"), result["confidence"]["score"])
    session["mastery_state"] = mastery_snapshot(engine.mastery_tracker.mastery_state)

    store.save("sessions.json", sessions)
    store.save("student_profiles.json", profiles)

    return {
        "evaluation": evaluation,
        "result": result,
        "current_question": session["current_question"],
        "student_profile": profiles[payload.session_id],
    }


@app.get("/analytics/{session_id}")
def analytics(session_id: str):
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    engine = AdaptiveLearningEngine(questions, subject=session.get("topic"))
    engine.history = session.get("engine_history", [])
    mastery_state = session.get("mastery_state", engine.mastery_tracker.mastery_state)
    report = build_progress_report(engine.history, mastery_state, engine.student_profile)
    return report


@app.post("/ai/question")
def ai_question(payload: GenerateQuestionRequest):
    return generate_question(payload.topic, payload.level, payload.difficulty)


@app.post("/ai/hint")
def ai_hint(payload: QuestionPayload):
    return {"hint": get_hint(payload.question)}


@app.post("/ai/explanation")
def ai_explanation(payload: QuestionPayload):
    return {"explanation": get_explanation(payload.topic)}


@app.post("/ai/adaptive-explanation")
def ai_adaptive_explanation(payload: QuestionPayload):
    return {"explanation": get_adaptive_explanation(payload.topic, payload.confidence_level)}


@app.post("/ai/example")
def ai_example(payload: QuestionPayload):
    return {"example": get_example(payload.topic)}


@app.post("/ai/wrong-answer")
def ai_wrong_answer(payload: Dict[str, Any]):
    return {
        "feedback": explain_wrong_answer(
            payload.get("question", ""),
            payload.get("student_answer", ""),
            payload.get("correct_answer", ""),
        )
    }


@app.get("/student-profile/{session_id}")
def student_profile(session_id: str):
    profile = profiles.get(session_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile
