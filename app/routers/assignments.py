from fastapi import APIRouter
from app.schemas.assignment_schema import AssignmentCreate
from app.db.supabase import supabase
from app.services.deadline_service import check_deadline_notifications

router = APIRouter(prefix="/assignments", tags=["assignments"])

@router.post("/create")
def create_assignment(data: AssignmentCreate):
    check_deadline_notifications()

    res = supabase.table("assignments").insert({
        "title": data.title,
        "question": data.question,
        "max_marks": data.max_marks,
        "teacher_id": data.teacher_id,
        "classroom_id": data.classroom_id,
        "deadline": data.deadline,
        "model_answer": data.model_answer
    }).execute()
    
    # ✅ NOTIFICATIONS (MOVE INSIDE FUNCTION)
    students = supabase.table("classroom_members") \
        .select("*") \
        .eq("classroom_id", data.classroom_id) \
        .execute().data

    for s in students:
        supabase.table("notifications").insert({
            "user_id": s["student_id"],
            "message": f"New assignment: {data.title}"
        }).execute()

    return res.data


@router.get("/classroom/{classroom_id}")
def get_assignments_by_class(classroom_id: str):
    try:
        res = supabase.table("assignments").select("*").eq("classroom_id", classroom_id).execute()
        return res.data
    except Exception as e:          
        return {"error": str(e)}

@router.get("/teacher/{teacher_id}")
def teacher_assignments(teacher_id: str):

    res = supabase.table("assignments").select("*").eq("teacher_id", teacher_id).execute()

    return res.data


@router.get("/{assignment_id}")
def get_assignment_by_id(assignment_id: str):

    res = supabase.table("assignments").select("*").eq("id", assignment_id).execute()

    if not res.data:
        return {"error": "Assignment not found"}

    return res.data[0]