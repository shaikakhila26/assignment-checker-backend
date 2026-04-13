from fastapi import APIRouter, HTTPException
from app.db.supabase import supabase
from app.services.ai_service import evaluate_answer, evaluate_batch

router = APIRouter(prefix="/evaluation", tags=["evaluation"])


@router.post("/{assignment_id}")
def evaluate_assignment(assignment_id: str):
    assignment_res = supabase.table("assignments").select("*").eq("id", assignment_id).execute()
    if not assignment_res.data:
        raise HTTPException(status_code=404, detail="Assignment not found")

    assignment = assignment_res.data[0]
    max_marks = assignment.get("max_marks", 1) or 1

    submissions_res = supabase.table("submissions").select("*").eq("assignment_id", assignment_id).execute()
    submissions = submissions_res.data

    if not submissions:
        return {
            "assignment_id": assignment_id,
            "total_submissions": 0,
            "results": []
        }

    student_answers = [s["answer_text"] for s in submissions]

    batch_results = evaluate_batch(
        assignment["question"],
        assignment["model_answer"],
        student_answers,
        max_marks
    )

    saved_results = []

    for submission, result in zip(submissions, batch_results):
        row = {
            "submission_id": submission["id"],
            "score": result["score"],
            "prediction": result["prediction"],
            "predicted_class": result["predicted_class"],
            "prob_correct": result["prob_correct"],
            "prob_incorrect": result["prob_incorrect"],
            "feedback": result["feedback"]
        }

        existing = supabase.table("results").select("*").eq("submission_id", submission["id"]).execute()

        if existing.data:
            supabase.table("results").update(row).eq("submission_id", submission["id"]).execute()
        else:
            supabase.table("results").insert(row).execute()

        saved_results.append({
            "submission_id": submission["id"],
            "student_id": submission["student_id"],
            "answer_text": submission["answer_text"],
            "prediction": result["prediction"],
            "predicted_class": result["predicted_class"],
            "prob_correct": result["prob_correct"],
            "prob_incorrect": result["prob_incorrect"],
            "score": result["score"],
            "feedback": result["feedback"]
        })

    return {
        "assignment_id": assignment_id,
        "total_submissions": len(submissions),
        "max_marks": max_marks,
        "results": saved_results
    }


@router.post("/submission/{submission_id}")
def evaluate_single_submission(submission_id: str):
    submission_res = supabase.table("submissions").select("*").eq("id", submission_id).execute()
    if not submission_res.data:
        raise HTTPException(status_code=404, detail="Submission not found")

    submission = submission_res.data[0]

    assignment_res = supabase.table("assignments").select("*").eq("id", submission["assignment_id"]).execute()
    if not assignment_res.data:
        raise HTTPException(status_code=404, detail="Assignment not found")

    assignment = assignment_res.data[0]
    max_marks = assignment.get("max_marks", 1) or 1

    result = evaluate_answer(
        assignment["question"],
        assignment["model_answer"],
        submission["answer_text"],
        max_marks
    )

    row = {
        "submission_id": submission["id"],
        "score": result["score"],
        "prediction": result["prediction"],
        "predicted_class": result["predicted_class"],
        "prob_correct": result["prob_correct"],
        "prob_incorrect": result["prob_incorrect"],
        "feedback": result["feedback"],
        "released": False,
        "release_at": None
        
    }

    existing = supabase.table("results").select("*").eq("submission_id", submission_id).execute()

    if existing.data:
        supabase.table("results").update(row).eq("submission_id", submission_id).execute()
    else:
        supabase.table("results").insert(row).execute()

    return {
        "submission_id": submission_id,
        "student_id": submission["student_id"],
        "answer_text": submission["answer_text"],
        "max_marks": max_marks,
        "prediction": result["prediction"],
        "predicted_class": result["predicted_class"],
        "prob_correct": result["prob_correct"],
        "prob_incorrect": result["prob_incorrect"],
        "score": result["score"],
        "feedback": result["feedback"]
    }