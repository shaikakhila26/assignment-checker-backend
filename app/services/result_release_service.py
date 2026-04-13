from datetime import datetime
from app.db.supabase import supabase

def auto_release_results():

    now = datetime.utcnow()

    results = supabase.table("results") \
        .select("*") \
        .eq("released", False) \
        .not_.is_("release_at", None) \
        .execute().data

    for r in results:
        try:
            release_time = datetime.fromisoformat(r["release_at"].replace("Z", ""))
            if release_time <= now:

                # release
                supabase.table("results") \
                    .update({"released": True}) \
                    .eq("id", r["id"]) \
                    .execute()

                # get submission
                submission = supabase.table("submissions") \
                    .select("*") \
                    .eq("id", r["submission_id"]) \
                    .execute().data[0]

                # notify
                supabase.table("notifications").insert({
                    "user_id": submission["student_id"],
                    "message": "Your scheduled result is now live 🎉"
                }).execute()
                
        except Exception as e:
            print(f"Error releasing result {r['id']}: {e}")