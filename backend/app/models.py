from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
import datetime
from .database import Base

class Survey(Base):
    __tablename__ = "surveys"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    questions = relationship("SurveyQuestion", back_populates="survey")
    submissions = relationship("SurveySubmission", back_populates="survey")

class SurveyQuestion(Base):
    __tablename__ = "survey_questions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    survey_id = Column(String, ForeignKey("surveys.id"))
    question_text = Column(String, nullable=False)
    order = Column(Integer, nullable=False)

    survey = relationship("Survey", back_populates="questions")

class SurveySubmission(Base):
    __tablename__ = "survey_submissions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    survey_id = Column(String, ForeignKey("surveys.id"))
    ip_address = Column(String)
    device = Column(String)
    browser = Column(String)
    os = Column(String)
    location = Column(String)
    started_at = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    overall_score = Column(Float, nullable=True)

    survey = relationship("Survey", back_populates="submissions")
    answers = relationship("SurveyAnswer", back_populates="submission")
    media_files = relationship("MediaFile", back_populates="submission")

class SurveyAnswer(Base):
    __tablename__ = "survey_answers"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    submission_id = Column(String, ForeignKey("survey_submissions.id"))
    question_id = Column(String, ForeignKey("survey_questions.id"))
    answer = Column(String)  # Yes/No
    face_detected = Column(Boolean, default=False)
    face_score = Column(Float, default=0.0)
    face_image_path = Column(String, nullable=True)

    submission = relationship("SurveySubmission", back_populates="answers")
    question = relationship("SurveyQuestion")

class MediaFile(Base):
    __tablename__ = "media_files"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    submission_id = Column(String, ForeignKey("survey_submissions.id"))
    type = Column(String) # video/image
    path = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    submission = relationship("SurveySubmission", back_populates="media_files")
