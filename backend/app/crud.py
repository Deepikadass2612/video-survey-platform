from sqlalchemy.orm import Session
from . import models, schemas
import uuid

def create_survey(db: Session, survey: schemas.SurveyCreate):
    db_survey = models.Survey(title=survey.title)
    db.add(db_survey)
    db.commit()
    db.refresh(db_survey)
    return db_survey

def get_survey(db: Session, survey_id: str):
    return db.query(models.Survey).filter(models.Survey.id == survey_id).first()

def add_question(db: Session, survey_id: str, question: schemas.QuestionCreate):
    db_question = models.SurveyQuestion(**question.dict(), survey_id=survey_id)
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question

def create_submission(db: Session, submission: schemas.SubmissionStart):
    db_submission = models.SurveySubmission(**submission.dict())
    db.add(db_submission)
    db.commit()
    db.refresh(db_submission)
    return db_submission

def get_submission(db: Session, submission_id: str):
    return db.query(models.SurveySubmission).filter(models.SurveySubmission.id == submission_id).first()

def create_answer(db: Session, submission_id: str, answer: schemas.AnswerCreate):
    db_answer = models.SurveyAnswer(
        submission_id=submission_id,
        question_id=answer.question_id,
        answer=answer.answer,
        face_detected=answer.face_detected,
        face_score=answer.face_score,
        face_image_path=answer.face_image_path
    )
    db.add(db_answer)
    db.commit()
    db.refresh(db_answer)
    return db_answer

def create_media_file(db: Session, submission_id: str, file_type: str, path: str):
    db_media = models.MediaFile(submission_id=submission_id, type=file_type, path=path)
    db.add(db_media)
    db.commit()
    db.refresh(db_media)
    return db_media

def complete_submission(db: Session, submission_id: str, overall_score: float):
    submission = get_submission(db, submission_id)
    if submission:
        submission.overall_score = overall_score
        # submission.completed_at = datetime.utcnow() # Handled via update if needed, or set automatically? Model has it nullable.
        import datetime
        submission.completed_at = datetime.datetime.utcnow()
        db.commit()
        db.refresh(submission)
    return submission

def publish_survey(db: Session, survey_id: str):
    survey = get_survey(db, survey_id)
    if survey:
        survey.is_active = True
        db.commit()
        db.refresh(survey)
    return survey
