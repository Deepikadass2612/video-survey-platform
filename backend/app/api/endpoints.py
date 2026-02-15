from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, models
from ..database import get_db
import shutil
import os
import uuid

import json
import zipfile
from fastapi.responses import FileResponse
import tempfile
from typing import Optional
import requests
from user_agents import parse
from PIL import Image
import io
import subprocess

router = APIRouter()

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/surveys", response_model=schemas.Survey)
def create_survey(survey: schemas.SurveyCreate, db: Session = Depends(get_db)):
    return crud.create_survey(db=db, survey=survey)

@router.post("/surveys/{survey_id}/questions", response_model=schemas.Question)
def create_question(survey_id: str, question: schemas.QuestionCreate, db: Session = Depends(get_db)):
    return crud.add_question(db=db, survey_id=survey_id, question=question)

@router.get("/surveys/{survey_id}", response_model=schemas.Survey)
def read_survey(survey_id: str, db: Session = Depends(get_db)):
    db_survey = crud.get_survey(db, survey_id=survey_id)
    if db_survey is None:
        raise HTTPException(status_code=404, detail="Survey not found")
    return db_survey

@router.post("/surveys/{survey_id}/start", response_model=schemas.SurveySubmission)
def start_submission(survey_id: str, request: Request, db: Session = Depends(get_db)):
    # Capture Metadata
    ip_address = request.client.host
    user_agent_string = request.headers.get("user-agent", "")
    user_agent = parse(user_agent_string)
    
    device = "Mobile" if user_agent.is_mobile else "Tablet" if user_agent.is_tablet else "PC"
    browser = f"{user_agent.browser.family} {user_agent.browser.version_string}"
    os_name = f"{user_agent.os.family} {user_agent.os.version_string}"
    
    # Location lookup (fallback to Unknown if fails)
    location = "Unknown"
    try:
        # Avoid local IP lookups
        if ip_address not in ["127.0.0.1", "localhost", "::1"]:
            resp = requests.get(f"http://ip-api.com/json/{ip_address}", timeout=2)
            if resp.status_code == 200:
                data = resp.json()
                location = data.get("country", "Unknown")
    except Exception:
        pass

    submission_data = schemas.SubmissionStart(
        survey_id=survey_id,
        ip_address=ip_address,
        device=device,
        browser=browser,
        os=os_name,
        location=location
    )

    return crud.create_submission(db=db, submission=submission_data)

@router.post("/submissions/{submission_id}/answers")
def submit_answer(submission_id: str, answer: schemas.AnswerCreate, db: Session = Depends(get_db)):
    return crud.create_answer(db=db, submission_id=submission_id, answer=answer)

@router.post("/submissions/{submission_id}/media")
async def upload_media(submission_id: str, file: UploadFile = File(...), type: str = Form(...), db: Session = Depends(get_db)):
    # type: 'video' or 'image'
    file_extension = file.filename.split(".")[-1]
    file_name = f"{submission_id}_{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, file_name)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return crud.create_media_file(db=db, submission_id=submission_id, file_type=type, path=file_path)

@router.post("/submissions/{submission_id}/complete")
def complete_submission(submission_id: str, completion: schemas.SubmissionComplete, db: Session = Depends(get_db)):
    return crud.complete_submission(db=db, submission_id=submission_id, overall_score=completion.overall_score)

@router.post("/surveys/{survey_id}/publish", response_model=schemas.Survey)
def publish_survey(survey_id: str, db: Session = Depends(get_db)):
    db_survey = crud.get_survey(db, survey_id=survey_id)
    if not db_survey:
        raise HTTPException(status_code=404, detail="Survey not found")
    
    # Requirement: Exactly 5 questions
    if len(db_survey.questions) != 5:
        raise HTTPException(status_code=400, detail=f"Survey must have exactly 5 questions. Found {len(db_survey.questions)}.")
        
    return crud.publish_survey(db=db, survey_id=survey_id)

@router.get("/submissions/{submission_id}/export")
def export_submission(submission_id: str, db: Session = Depends(get_db)):
    submission = crud.get_submission(db, submission_id)
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    # Structure responses for metadata.json
    responses_data = []
    
    # Pre-fetch question text map
    question_map = {q.id: q for q in submission.survey.questions}
    
    for answer in submission.answers:
        question_text = question_map.get(answer.question_id).question_text if answer.question_id in question_map else "Unknown Question"
        order = question_map.get(answer.question_id).order if answer.question_id in question_map else 0
        
        # Determine image filename in ZIP (must match Requirement 7/8)
        face_image_filename = f"/images/q{order}_face.png" if answer.face_image_path else None
        
        responses_data.append({
            "question": question_text,
            "answer": answer.answer,
            "face_detected": answer.face_detected,
            "score": answer.face_score,
            "face_image": face_image_filename
        })

    # create metadata.json
    metadata = {
        "submission_id": submission.id,
        "survey_id": submission.survey_id,
        "started_at": submission.started_at.isoformat() if submission.started_at else None,
        "completed_at": submission.completed_at.isoformat() if submission.completed_at else None,
        "ip_address": submission.ip_address,
        "device": submission.device,
        "browser": submission.browser,
        "os": submission.os,
        "location": submission.location,
        "overall_score": submission.overall_score,
        "responses": responses_data
    }

    # Create ZIP
    zip_filename = f"submission_{submission_id}.zip"
    zip_path = os.path.join(tempfile.gettempdir(), zip_filename)

    with zipfile.ZipFile(zip_path, 'w') as zipf:
        # Add metadata.json
        zipf.writestr("metadata.json", json.dumps(metadata, indent=2))
        
        # Add media files (Videos) - Stitch into full_session.mp4
        videos = [m for m in submission.media_files if m.type == 'video']
        if videos:
            # Create a concat list for ffmpeg
            concat_file_path = os.path.join(tempfile.gettempdir(), f"concat_{submission_id}.txt")
            with open(concat_file_path, "w") as f:
                for v in videos:
                    # ffmpeg needs absolute path and escaping if complex, but these are simple
                    f.write(f"file '{os.path.abspath(v.path)}'\n")
            
            stitched_video_path = os.path.join(tempfile.gettempdir(), f"full_{submission_id}.mp4")
            try:
                # Use ffmpeg -f concat -safe 0 -i list.txt -c copy output.mp4
                subprocess.run([
                    "ffmpeg", "-y", "-f", "concat", "-safe", "0", 
                    "-i", concat_file_path, "-c", "copy", stitched_video_path
                ], check=True, capture_output=True)
                
                zipf.write(stitched_video_path, "videos/full_session.mp4")
            except Exception as e:
                # Fallback: add segments individually if stitching fails
                for i, media in enumerate(videos):
                    if os.path.exists(media.path):
                        zipf.write(media.path, f"videos/segment_{i+1}.webm")
            finally:
                if os.path.exists(concat_file_path): os.remove(concat_file_path)
        
        # Add face images from answers - Rename to images/qX_face.png as per requirement
        question_map = {q.id: q for q in submission.survey.questions}
        for answer in submission.answers:
            if answer.face_image_path and os.path.exists(answer.face_image_path):
                order = question_map.get(answer.question_id).order if answer.question_id in question_map else 0
                
                # Requirement 7: /images/q1_face.png (PNG format)
                # Convert to PNG if it's JPG
                img = Image.open(answer.face_image_path)
                png_bio = io.BytesIO()
                img.save(png_bio, format="PNG")
                
                arcname = f"images/q{order}_face.png"
                zipf.writestr(arcname, png_bio.getvalue())

    return FileResponse(zip_path, media_type="application/zip", filename=zip_filename)
