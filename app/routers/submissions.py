from fastapi import APIRouter
from app.schemas.submission_schema import SubmissionCreate
from app.db.supabase import supabase
from datetime import datetime,timezone
from app.services.deadline_service import check_deadline_notifications

router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post("/submit")
def submit_answer(data: SubmissionCreate):
    check_deadline_notifications()

    # ✅ CHECK IF ALREADY SUBMITTED
    existing = supabase.table("submissions") \
        .select("*") \
        .eq("assignment_id", data.assignment_id) \
        .eq("student_id", data.student_id) \
        .execute()

    if existing.data:
        return {"error": "Already submitted"}


    # ✅ FETCH ASSIGNMENT SAFELY
    assignment_res = supabase.table("assignments") \
        .select("*") \
        .eq("id", data.assignment_id) \
        .execute()

    if not assignment_res.data:
        return {"error": "Assignment not found"}

    assignment = assignment_res.data[0]


    # ✅ CHECK DEADLINE
    if assignment.get("deadline"):
        deadline = datetime.fromisoformat(assignment["deadline"]).replace(tzinfo=timezone.utc)
    if datetime.utcnow().replace(tzinfo=timezone.utc) > deadline:
        return {"error": "Deadline passed"}


    # ✅ INSERT SUBMISSION
    res = supabase.table("submissions").insert(data.dict()).execute()


    # 🔔 NOTIFY TEACHER
    supabase.table("notifications").insert({
        "user_id": assignment["teacher_id"],
        "message": "New submission received"
    }).execute()


    return res.data


# ✅ GET ALL SUBMISSIONS FOR ASSIGNMENT
@router.get("/assignment/{assignment_id}")
def get_submissions(assignment_id: str):

    res = supabase.table("submissions") \
        .select("*") \
        .eq("assignment_id", assignment_id) \
        .execute()

    return res.data


# ✅ GET ALL SUBMISSIONS BY STUDENT
@router.get("/student/{student_id}")
def get_student_submissions(student_id: str):

    res = supabase.table("submissions") \
        .select("*") \
        .eq("student_id", student_id) \
        .execute()

    return res.data