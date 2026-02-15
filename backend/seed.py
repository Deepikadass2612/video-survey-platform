import sys
import os

# Ensure we can import app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app import models
import uuid

def seed():
    print("Connecting to database...")
    db = SessionLocal()
    
    survey_id = "demo-survey"
    print(f"Checking for survey: {survey_id}")
    existing = db.query(models.Survey).filter(models.Survey.id == survey_id).first()
    
    if not existing:
        print(f"Creating survey {survey_id}...")
        survey = models.Survey(
            id=survey_id,
            title="Demo Survey",
            is_active=True
        )
        db.add(survey)
        db.commit()
        
        questions = [
            {"question_text": "Do you like coding?", "order": 1},
            {"question_text": "Have you used Next.js before?", "order": 2},
            {"question_text": "Is privacy important to you?", "order": 3},
            {"question_text": "Do you prefer backend over frontend?", "order": 4},
            {"question_text": "Are you ready for the next challenge?", "order": 5},
        ]
        
        for q in questions:
            db_q = models.SurveyQuestion(
                id=str(uuid.uuid4()),
                survey_id=survey_id,
                question_text=q["question_text"],
                order=q["order"]
            )
            db.add(db_q)
        db.commit()
        print("Seeding complete.")
    else:
        print("Survey already exists.")
    db.close()

if __name__ == "__main__":
    seed()
