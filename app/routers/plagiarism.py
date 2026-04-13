from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

from app.services.plagiarism_service import check_plagiarism

router = APIRouter(prefix="/plagiarism", tags=["Plagiarism"])


class StudentAnswer(BaseModel):
    student_id: str
    answer: str


class PlagiarismRequest(BaseModel):
    assignment_id: str
    question: str
    student_answers: List[StudentAnswer]


@router.post("/check")
def check_plagiarism_api(data: PlagiarismRequest):

    answers = [s.dict() for s in data.student_answers]

    results = check_plagiarism(answers)

    return {
        "assignment_id": data.assignment_id,
        "results": results
    }