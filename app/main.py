from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, assignments, submissions, evaluation, results, classrooms,profile,notifications
from app.services.deadline_service import check_deadline_notifications
from app.services.result_release_service import auto_release_results
from app.services.plagiarism_service import check_plagiarism
from app.routers import plagiarism

app = FastAPI(title="Assignment Checker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://assignment-checker-frontend.vercel.app"
        
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(assignments.router)
app.include_router(submissions.router)
app.include_router(evaluation.router)
app.include_router(results.router)
app.include_router(classrooms.router)
app.include_router(profile.router)
app.include_router(notifications.router)
app.include_router(plagiarism.router)

@app.get("/")
def home():
    check_deadline_notifications()  # Check deadlines on each API call (can be optimized with a scheduler)
    auto_release_results()          # Check for result releases on each API call (can be optimized with a scheduler)
    return {"message": "Assignment Checker API running"}