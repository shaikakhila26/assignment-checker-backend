from pydantic import BaseModel

class SubmissionCreate(BaseModel):
    assignment_id: str
    student_id: str
    answer_text: str