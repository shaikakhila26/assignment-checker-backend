from fastapi import APIRouter , HTTPException
from app.schemas.user_schema import UserSignup, UserLogin
from app.db.supabase import supabase
from app.core.security import hash_password, verify_password, create_token

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup")
def signup(user: UserSignup):

    existing = supabase.table("users").select("*").eq("email", user.email).execute()

    if existing.data:
        raise HTTPException(status_code=400, detail="email already registered")

    hashed = hash_password(user.password)

    data = {
        "name": user.name,
        "email": user.email,
        "password": hashed,
        "role": user.role
    }

    supabase.table("users").insert(data).execute()

    return {"message": "user created"}

@router.post("/login")
def login(user: UserLogin):

    res = supabase.table("users").select("*").eq("email", user.email).execute()

    if not res.data:
        raise HTTPException(status_code=404, detail="User not found")

    db_user = res.data[0]

    if not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # 🔴 ROLE VERIFICATION
    if user.role != db_user["role"]:
        raise HTTPException(status_code=401, detail="Incorrect role selected")

    token = create_token({"user_id": db_user["id"], "role": db_user["role"]})

    return {
        "token": token,
        "role": db_user["role"],
        "user_id": db_user["id"],
        "name": db_user["name"]
    }