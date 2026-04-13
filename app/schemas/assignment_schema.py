from pydantic import BaseModel

class AssignmentCreate(BaseModel):
    title: str
    question: str
    max_marks: int
    teacher_id: str
    classroom_id: str   
    deadline: str
    model_answer: str