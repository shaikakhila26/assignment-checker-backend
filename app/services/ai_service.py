import os
import numpy as np
from sentence_transformers import CrossEncoder

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "saved_model", "correctness_crossencoder_model")

model = CrossEncoder(r'C:\Users\bujja\OneDrive\Desktop\assignment-checker\assignment-checker-backend\saved_model\correctness_crossencoder_model')

def softmax(x):
    e_x = np.exp(x - np.max(x))
    return e_x / e_x.sum()

def build_pair(question: str, reference_answer: str, student_answer: str):
    return (
        f"Question: {question} Reference Answer: {reference_answer}",
        f"Student Answer: {student_answer}"
    )

def decide_label_and_marks(prob_correct: float, max_marks: float):
    if prob_correct >= 0.70:
        return "correct", float(max_marks), 0
    elif prob_correct >= 0.40:
        return "partial", float(max_marks) * 0.5, 2
    else:
        return "incorrect", 0.0, 1

def generate_feedback(label: str):
    if label == "correct":
        return "Answer matches the reference meaning well."
    elif label == "partial":
        return "Answer is close to the reference meaning but is incomplete or not fully accurate."
    else:
        return "Answer does not sufficiently match the reference meaning."

def evaluate_answer(question: str, model_answer: str, student_answer: str, max_marks: float = 1.0):
    pair = build_pair(question, model_answer, student_answer)

    scores = model.predict([pair])      # logits
    probs = softmax(scores[0])          # [prob_correct, prob_incorrect]

    prob_correct = float(probs[0])
    prob_incorrect = float(probs[1])

    prediction, marks, predicted_class = decide_label_and_marks(prob_correct, max_marks)
    feedback = generate_feedback(prediction)

    return {
        "prediction": prediction,
        "predicted_class": predicted_class,
        "prob_correct": prob_correct,
        "prob_incorrect": prob_incorrect,
        "score": marks,
        "feedback": feedback
    }

def evaluate_batch(question: str, model_answer: str, student_answers: list[str], max_marks: float = 1.0):
    pairs = [build_pair(question, model_answer, ans) for ans in student_answers]
    scores = model.predict(pairs)

    results = []
    for score in scores:
        probs = softmax(score)

        prob_correct = float(probs[0])
        prob_incorrect = float(probs[1])

        prediction, marks, predicted_class = decide_label_and_marks(prob_correct, max_marks)
        feedback = generate_feedback(prediction)

        results.append({
            "prediction": prediction,
            "predicted_class": predicted_class,
            "prob_correct": prob_correct,
            "prob_incorrect": prob_incorrect,
            "score": marks,
            "feedback": feedback
        })

    return results