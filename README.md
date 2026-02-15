# Video Survey Platform

A privacy-first video survey platform with face detection, built with Next.js, FastAPI, and PostgreSQL.

## 🚀 Features
- **5-Step Video Survey**: Interactive UI with live camera feed and "Exactly 5 Questions" enforcement.
- **Privacy First**: Automatically captures OS, Browser, Device, and IP-based Location without personal identifiers.
- **Face Detection**: Real-time face detection and visibility scoring using MediaPipe.
- **Data Export**: Download a ZIP containing `metadata.json`, a stitched `full_session.mp4` video, and PNG face snapshots.
- **Micro-Animations**: Smooth transitions between survey steps for a premium feel.

## 🛠️ Tech Stack
- **Frontend**: Next.js 14, TailwindCSS, MediaPipe (Face Mesh)
- **Backend**: FastAPI, SQLAlchemy, ffmpeg (for video processing)
- **Database**: PostgreSQL (Docker), SQLite (Local fallback)
- **Containerization**: Docker, Docker Compose

## 📋 Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local dev)
- Python 3.11+ (for local dev)

## 🏃‍♂️ Quick Start (Docker)
The easiest way to run the application is using Docker.

1.  **Start Services**:
    ```bash
    ./run_docker.bat
    ```
    This script will build the images, start the containers, and seed the demo data.

2.  **Access the App**:
    - Frontend: [http://localhost:3000](http://localhost:3000)
    - Backend API: [http://localhost:8000/docs](http://localhost:8000/docs)

3.  **Take the Survey**:
    - Go to `http://localhost:3000` and click "Start Demo Survey".
    - Allow camera permissions.
    - Complete the 5 questions.

## 🏗️ Architecture Overview
The application follows a standard client-server architecture.

### Frontend (Next.js)
- **State Management**: React hooks manage the survey flow and media capture state.
- **Face Detection**: Client-side execution via MediaPipe Face Mesh reduces server load and ensures privacy.
- **API Client**: Axios-based client for interacting with the FastAPI backend.

### Backend (FastAPI)
- **RESTful API**: Structured endpoints with Pydantic validation.
- **Metadata Service**: Automatic parsing of User-Agent and GeoIP lookups.
- **Media Processor**: Uses `ffmpeg` to stitch sequential video segments into a single file and `Pillow` for image format conversion (JPG to PNG).

## 💾 Database Design
We use a relational database with the following schema:
- **surveys**: Survey metadata (title, active status).
- **survey_questions**: Questions linked to a survey.
- **survey_submissions**: Session metadata (IP, device, time).
- **survey_answers**: Individual answers linked to submission and question.
- **media_files**: Records of uploaded videos/images.

## ⚖️ Design Reasoning & Trade-offs

### 1. Client-Side Face Detection
**Decision**: Use MediaPipe Face Mesh on the client.
- **Reasoning**: This provides instant feedback to users (UX), reduces server-side CPU/bandwidth load, and aligns with "Privacy First" by ensuring biometric processing happens on the user's device.
- **Trade-off**: Relies on the user's device capabilities; very old browsers/devices might struggle.

### 2. Video Stitching on Export
**Decision**: Capture segments but stitch into `full_session.mp4` on export.
- **Reasoning**: Requirement 7 mandates a single continuous video. By stitching on-demand via `ffmpeg`, we maintain the reliability of segment uploads while delivering the requested format.
- **Trade-off**: The export API call is computationally expensive for the server. In a production environment, this should be an asynchronous background task with a status callback or email notification.

### 3. Filesystem Media Storage
**Decision**: Store binary files on the server filesystem.
- **Reasoning**: Highly performant and simple for the current scope.
- **Trade-off**: Not horizontally scalable. A production version would replace this with an S3-compatible object store.

### 4. Metadata Capture
**Decision**: Backend-driven metadata capture.
- **Reasoning**: Capturing IP and User-Agent on the backend is more reliable and secure than trusting client-side reporting.

## ⚠️ Known Limitations
- **Camera Access**: Requires a secure context (HTTPS or localhost).
- **Concurrency**: The current `ffmpeg` stitching is synchronous; multiple concurrent exports might slow down the API.
- **Browser APIs**: Some mobile browsers might restrict auto-play or multiple `getUserMedia` calls without specific user interactions.

## 📝 API Documentation
See [http://localhost:8000/docs](http://localhost:8000/docs) for interactive Swagger UI.

### Key Endpoints
- `POST /api/surveys`: Create survey
- `POST /api/surveys/{id}/publish`: Publish survey (enforces 5 questions)
- `POST /api/surveys/{id}/start`: Initialize submission (auto-captures metadata)
- `GET /api/submissions/{id}/export`: Download metadata and media ZIP
