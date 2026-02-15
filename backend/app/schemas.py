from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class QuestionBase(BaseModel):
    question_text: str
    order: int

class QuestionCreate(QuestionBase):
    pass

class Question(QuestionBase):
    id: str
    survey_id: str

    class Config:
        from_attributes = True

class SurveyBase(BaseModel):
    title: str

class SurveyCreate(SurveyBase):
    pass

class Survey(SurveyBase):
    id: str
    is_active: bool
    created_at: datetime
    questions: List[Question] = []

    class Config:
        from_attributes = True

class SubmissionStart(BaseModel):
    survey_id: str
    ip_address: Optional[str] = None
    device: Optional[str] = None
    browser: Optional[str] = None
    os: Optional[str] = None
    location: Optional[str] = None

class AnswerCreate(BaseModel):
    question_id: str
    answer: str
    face_detected: bool
    face_score: float
    face_image_path: Optional[str] = None # Will be populated after upload

class SubmissionComplete(BaseModel):
    overall_score: Optional[float] = None # Or calculated backend-side?

class SurveyAnswer(BaseModel):
    id: str
    submission_id: str
    question_id: str
    answer: str
    face_detected: bool
    face_score: float
    face_image_path: Optional[str] = None

    class Config:
        from_attributes = True

class MediaFile(BaseModel):
    id: str
    submission_id: str
    type: str
    path: str
    created_at: datetime

    class Config:
        from_attributes = True

class SurveySubmission(BaseModel):
    id: str
    survey_id: str
    ip_address: Optional[str] = None
    device: Optional[str] = None
    browser: Optional[str] = None
    os: Optional[str] = None
    location: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None
    overall_score: Optional[float] = None
    
    answers: List[SurveyAnswer] = []
    media_files: List[MediaFile] = []

    class Config:
        from_attributes = True
