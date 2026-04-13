from fastapi import APIRouter, UploadFile, File
from app.db.supabase import supabase
from app.core.security import hash_password, verify_password

router = APIRouter(prefix="/profile", tags=["profile"])


# ✅ UPLOAD AVATAR
@router.post("/upload/{user_id}")
async def upload_avatar(user_id: str, file: UploadFile = File(...)):

    file_bytes = await file.read()
    filename = f"{user_id}.png"

    supabase.storage.from_("avatars").upload(
        filename,
        file_bytes,
        {"upsert": "true"}
    )

    public_url = supabase.storage.from_("avatars").get_public_url(filename)

    supabase.table("users").update({
        "avatar_url": public_url
    }).eq("id", user_id).execute()

    return {"avatar_url": public_url}


# ✅ GET PROFILE
@router.get("/{user_id}")
def get_profile(user_id: str):

    res = supabase.table("users") \
        .select("id,name,email,phone,gender,avatar_url") \
        .eq("id", user_id) \
        .execute()

    return res.data[0]


# ✅ UPDATE PROFILE
@router.post("/update/{user_id}")
def update_profile(user_id: str, data: dict):

    supabase.table("users").update({
        "name": data.get("name"),
        "phone": data.get("phone"),
        "gender": data.get("gender")
    }).eq("id", user_id).execute()

    return {"message": "Profile updated"}


@router.post("/change-password/{user_id}")
def change_password(user_id: str, data: dict):

    user = supabase.table("users").select("*").eq("id", user_id).execute().data[0]

    stored_password = user["password"]
    print("INPUT:", data["old_password"])
    print("DB:", user["password"])
    print("VERIFY:", verify_password(data["old_password"], user["password"]))

    # ✅ handle both hashed + plain text (temporary fix)
    if stored_password.startswith("$2b$"):
        valid = verify_password(data["old_password"], stored_password)
    else:
        valid = data["old_password"] == stored_password

    if not valid:
        return {"error": "Incorrect old password"}

    new_hashed = hash_password(data["new_password"])

    supabase.table("users").update({
        "password": new_hashed
    }).eq("id", user_id).execute()


    return {"message": "Password updated"}