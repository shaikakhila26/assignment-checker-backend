from fastapi import APIRouter
from app.db.supabase import supabase
from datetime import datetime
from app.schemas.result_schema import ScheduleRelease

router = APIRouter(prefix="/results", tags=["results"])

@router.get("/assignment/{assignment_id}")
def get_results(assignment_id: str):
    
    from app.services.result_release_service import auto_release_results
    auto_release_results()  # Ensure results are released if their time has come
    submissions = supabase.table("submissions").select("*").eq("assignment_id", assignment_id).execute().data

    results = []
    for s in submissions:
        result = supabase.table("results").select("*").eq("submission_id", s["id"]).execute().data
        results.append({
            "submission": s,
            "result": result[0] if result else None
        })

    return results

@router.get("/submission/{submission_id}")
def get_result_by_submission(submission_id: str):
    result = supabase.table("results").select("*").eq("submission_id", submission_id).execute()
    return result.data

@router.get("/student/{student_id}")
def get_student_results(student_id: str):
    
    from app.services.result_release_service import auto_release_results
    auto_release_results()  # Ensure results are released if their time has come

    submissions = supabase.table("submissions") \
        .select("*") \
        .eq("student_id", student_id) \
        .execute().data

    output = []
    now = datetime.utcnow()
    
    for s in submissions:
        result = supabase.table("results") \
            .select("*") \
            .eq("submission_id", s["id"]) \
            .execute().data
        
        result = result[0] if result else None
        
        if result:
            is_released = result.get("released", False)
            release_time = result.get("release_at")
            
            release_dt = None
            if release_time:
                try:
                    release_dt = datetime.fromisoformat(release_time.replace("Z", ""))
                except Exception as e:
                    print(f"Error parsing release time for result {result['id']}: {e}")
                    release_dt = None
                    
            
            if not is_released:
                if not release_dt or release_dt > now:
                    result = None  # Hide result if not released and release time is in the future

        output.append({
            "submission": s,
            "result": result
        })

    return output

@router.post("/release/submission/{submission_id}")
def release_single(submission_id: str):

    try:
        # update result
        supabase.table("results") \
            .update({"released": True}) \
            .eq("submission_id", submission_id) \
            .execute()

        # get submission
        submission = supabase.table("submissions") \
            .select("*") \
            .eq("id", submission_id) \
            .execute().data[0]

        # notify student
        supabase.table("notifications").insert({
            "user_id": submission["student_id"],
            "message": "Your result has been released 🎉"
        }).execute()

        return {"message": "Result released"}

    except Exception as e:
        return {"error": str(e)}
    
@router.post("/revoke/{submission_id}")
def revoke_result(submission_id: str):

    try:
        supabase.table("results") \
            .update({"released": False}) \
            .eq("submission_id", submission_id) \
            .execute()

        return {"message": "Result revoked"}

    except Exception as e:
        return {"error": str(e)}
    

@router.post("/schedule/{assignment_id}")
def schedule_release(assignment_id: str, data: ScheduleRelease):

    try:
        submissions = supabase.table("submissions") \
            .select("*") \
            .eq("assignment_id", assignment_id) \
            .execute().data

        submission_ids = [s["id"] for s in submissions]

        supabase.table("results") \
            .update({"release_at": data.release_at, "released": False}) \
            .in_("submission_id", submission_ids) \
            .execute()

        return {"message": "Release scheduled"}

    except Exception as e:
        return {"error": str(e)}