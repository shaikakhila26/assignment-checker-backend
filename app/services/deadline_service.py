from app.db.supabase import supabase
from datetime import datetime, timedelta


def check_deadline_notifications():
    try:
        now = datetime.utcnow()
        next_24h = now + timedelta(hours=24)

        assignments = supabase.table("assignments") \
            .select("*") \
            .eq("reminder_sent", False) \
            .execute().data

        for a in assignments:

            if not a.get("deadline"):
                continue

            deadline = datetime.fromisoformat(a["deadline"])

            # ✅ if within next 24 hours
            if now < deadline <= next_24h:

                # get students in classroom
                students = supabase.table("classroom_members") \
                    .select("*") \
                    .eq("classroom_id", a["classroom_id"]) \
                    .execute().data

                for s in students:
                    supabase.table("notifications").insert({
                        "user_id": s["student_id"],
                        "message": f"⏰ Deadline tomorrow for: {a['title']}"
                    }).execute()

                # ✅ mark reminder sent
                supabase.table("assignments") \
                    .update({"reminder_sent": True}) \
                    .eq("id", a["id"]) \
                    .execute()

    except Exception as e:
        print("Deadline check error:", e)