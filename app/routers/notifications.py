from fastapi import APIRouter
from app.db.supabase import supabase

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/{user_id}")
def get_notifications(user_id: str):
    try:
        res = supabase.table("notifications") \
            .select("*") \
            .eq("user_id", user_id) \
            .order("created_at", desc=True) \
            .execute()

        return res.data or []

    except Exception as e:
        print("Notification error:", e)
        return []   # ✅ ALWAYS return array


@router.post("/read/{notification_id}")
def mark_as_read(notification_id: str):
    try:
        supabase.table("notifications") \
            .update({"seen": True}) \
            .eq("id", notification_id) \
            .execute()

        return {"message": "Marked as read"}

    except Exception as e:
        return {"error": str(e)}