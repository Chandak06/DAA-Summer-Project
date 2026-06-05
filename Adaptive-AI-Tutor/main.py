import time

from analytics import build_progress_report
from engine import AdaptiveLearningEngine, detect_weak_topics
from utils import load_questions, normalize_text
from response_toolkit import run_response_toolkit


def _format_topics(weak_topics):
    if not weak_topics:
        return "None yet"
    return ", ".join(f"{item['subject']}::{item['topic']} ({item['mastery']})" for item in weak_topics)


def run_adaptive_quiz():
    questions = load_questions()
    if not questions:
        print("No questions found. Add JSON files under data/ or use questions.json as a fallback.")
        return

    available_subjects = sorted({question["subject"] for question in questions})
    print("Adaptive AI Learning Assistant")
    print("Available subjects:", ", ".join(available_subjects))
    print("Type 'hint' to see a hint, or 'quit' to stop.")

    subject_choice = input("\nChoose a subject or press Enter for all subjects: ").strip()
    if subject_choice and normalize_text(subject_choice) not in {normalize_text(subject) for subject in available_subjects}:
        print("Subject not found. Falling back to all subjects.")
        subject_choice = ""

    engine = AdaptiveLearningEngine(questions, subject=subject_choice or None)
    current_reference_question = None

    while True:
        weak_topics = detect_weak_topics(engine.mastery_tracker.mastery_state)
        question = engine.select_next_question(reference_question=current_reference_question, weak_topics=weak_topics)

        if not question:
            print("No more questions available.")
            break

        print("\nSubject:", question["subject"])
        print("Topic:", question["topic"])
        if question.get("subtopic"):
            print("Subtopic:", question["subtopic"])
        print("Difficulty:", question["difficulty"])
        print("Question:")
        print(question["question"])

        used_hint = False
        start_time = time.time()
        while True:
            user_answer = input("\nYour answer: ").strip()

            if user_answer.lower() == "quit":
                print("Stopping session.")
                report = build_progress_report(engine.history, engine.mastery_tracker.mastery_state)
                print("Total attempts:", report["total_attempts"])
                print("Accuracy:", report["accuracy"], "%")
                print("Average time:", report["average_time"], "seconds")
                print("Average confidence:", report["average_confidence"])
                print("Weak topics:", _format_topics(report["weak_topics"]))
                return

            if user_answer.lower() == "hint":
                used_hint = True
                print("Hint:", question.get("hint") or "No hint available.")
                continue

            break

        time_taken = time.time() - start_time
        evaluation = engine.evaluate_attempt(question, user_answer)
        result = engine.process_attempt(question, evaluation["correct"], time_taken, used_hint=used_hint)

        print("Mastery score:", result["mastery"]["mastery_score"])
        print("Mastery level:", result["mastery_level"])
        print("Next difficulty:", result["decision"]["next_difficulty"])
        print("Recommendation:", result["recommendation"]["action"], "->", result["recommendation"]["recommended_topic"])

        if not evaluation["correct"] and question.get("explanation"):
            print("Explanation:", question["explanation"])
        elif evaluation["correct"] and result["decision"]["mode"] == "reinforcement" and question.get("explanation"):
            print("Reinforcement:", question["explanation"])

        current_reference_question = (
            question if result["decision"]["mode"] in {"reinforcement", "retry_similar_concept", "easier_question"} else None
        )

        continue_choice = input("Press Enter for the next question or type 'quit' to stop: ").strip().lower()
        if continue_choice == "quit":
            break

    report = build_progress_report(engine.history, engine.mastery_tracker.mastery_state, engine.student_profile)
    print("Total attempts:", report["total_attempts"])
    print("Accuracy:", report["accuracy"], "%")
    print("Average time:", report["average_time"], "seconds")
    print("Average confidence:", report["average_confidence"])
    print("Weak topics:", _format_topics(report["weak_topics"]))
    print("Confidence calibration:", report["confidence_calibration"])
    print("Learning velocity:", report["learning_velocity"])


def main():
    print("Adaptive AI Tutor")
    print("1. Adaptive quiz tutor")
    print("2. Educational response toolkit")

    choice = input("Choose a mode [1/2]: ").strip()
    if choice == "2":
        run_response_toolkit()
        return

    run_adaptive_quiz()


if __name__ == "__main__":
    main()