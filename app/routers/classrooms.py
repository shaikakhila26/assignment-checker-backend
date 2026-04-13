from fastapi import APIRouter
from app.db.supabase import supabase
import random, string
from app.services.deadline_service import check_deadline_notifications

router = APIRouter(prefix="/classrooms", tags=["classrooms"])

def generate_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


@router.post("/create")
def create_classroom(data: dict):

    code = generate_code()

    res = supabase.table("classrooms").insert({
        "name": data["name"],
        "subject": data["subject"],
        "teacher_id": data["teacher_id"],
        "code": code
    }).execute()

    return res.data[0]


@router.post("/join")
def join_classroom(data: dict):

    classroom = supabase.table("classrooms").select("*").eq("code", data["code"]).execute()

    if not classroom.data:
        return {"error": "Invalid class code"}

    class_id = classroom.data[0]["id"]

    supabase.table("classroom_members").insert({
        "classroom_id": class_id,
        "student_id": data["student_id"]
    }).execute()

    return {"message": "Joined successfully", "classroom": classroom.data[0]}


@router.get("/teacher/{teacher_id}")
def teacher_classes(teacher_id: str):

    res = supabase.table("classrooms").select("*").eq("teacher_id", teacher_id).execute()

    return res.data


@router.get("/student/{student_id}")
def student_classes(student_id: str):
    try:
        members = supabase.table("classroom_members").select("*").eq("student_id", student_id).execute().data

        class_ids = [m["classroom_id"] for m in members]

        if not class_ids:
            return []

        classes = supabase.table("classrooms").select("*").in_("id", class_ids).execute()

        return classes.data
    except Exception as e:
        return {"error": str(e)}