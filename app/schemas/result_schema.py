# app/schemas/result_schema.py

from pydantic import BaseModel

class ScheduleRelease(BaseModel):
    release_at: str