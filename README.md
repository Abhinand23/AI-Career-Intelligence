# AI Career Intelligence Platform

An AI-powered career management platform that helps job seekers organize job applications, analyze resume compatibility with job descriptions, and prepare for technical and behavioral interviews.

**Live Demo:** https://ai-career-intelligence-pink.vercel.app  
**GitHub Repository:** https://github.com/Abhinand23/AI-Career-Intelligence

---

## Overview

The AI Career Intelligence Platform is a full-stack web application designed to simplify and improve the job search process.

It combines application tracking, AI-powered resume analysis, and interview preparation in one workspace.

The platform uses Google's Gemini API to generate personalized resume feedback and interview questions.

## Features

### 1. Application Tracker
- Create, view, edit, and delete job applications.
- Track application statuses.
- Search applications by company, role, location, and status.
- Filter applications by application status.
- View dashboard statistics and application pipeline charts.
- Store application data in a persistent database.

### 2. AI Resume Matcher
- Upload resumes in PDF format.
- Extract resume text automatically.
- Compare resume content against a job description.
- Generate an AI-estimated resume match score.
- Identify matching and missing skills.
- Receive actionable resume improvement suggestions.

### 3. AI Interview Preparation
- Generate interview questions using Google Gemini.
- Choose Technical, Behavioral, or Mixed interview modes.
- Generate five questions per request.
- View suggested model answers.
- Understand what interviewers look for in each answer.

### 4. Dashboard
- View total applications.
- Track interviews, assessments, and offers.
- Visualize the application pipeline.
- View recently submitted applications.


---

## Screenshots

### Dashboard
![Dashboard](frontend/public/screenshots/dashboard.png)

### My Applications
![My Applications](frontend/public/screenshots/applications.png)

### AI Resume Matcher
![AI Resume Matcher](frontend/public/screenshots/resume-matcher.png)

### AI Interview Preparation
![Interview Preparation](frontend/public/screenshots/interview-prep.png)


---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | SQLite (local), Neon PostgreSQL (production) |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| AI Integration | Google Gemini API |
| PDF Processing | pypdf |
| Frontend Styling | CSS |
| Testing | pytest, Oxlint, TypeScript |
| Version Control | Git, GitHub |
| Backend Deployment | Render |
| Frontend Deployment | Vercel |

---

## System Architecture

```text
                USER
                  |
                  v
        React + TypeScript
             (Vercel)
                  |
                  v
          FastAPI Backend
              (Render)
             /        \
            v          v
      PostgreSQL    Gemini API
        (Neon)      (Google AI)
            |          |
            v          v
      Application   Resume Analysis
       Tracking     Interview Prep
```

The frontend communicates with the FastAPI backend through REST API endpoints.

SQLAlchemy manages database operations, while Google Gemini provides AI-powered functionality.

---

## Project Structure

```text
AI-Career-Intelligence/
|
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── schemas.py
│   │
│   ├── test_api.py
│   ├── test_cors.py
│   ├── test_database.py
│   ├── test_gemini_config.py
│   ├── test_gemini_connection.py
│   ├── test_health.py
│   ├── test_interview_prep.py
│   ├── test_resume_extract.py
│   ├── test_resume_match.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── types/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

Install the following:

- Python 3.10 or newer
- Node.js 22 or newer
- npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Abhinand23/AI-Career-Intelligence.git

cd AI-Career-Intelligence
```

### 2. Backend Setup

Navigate to the backend:

```bash
cd backend
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create your local environment file:

```bash
cp .env.example .env
```

Open `.env` and configure your own Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

For local development, SQLite is used by default.

To use PostgreSQL, configure `DATABASE_URL` with your own PostgreSQL connection string.

Never commit your `.env` file or expose API keys publicly.

### 4. Start the Backend

```bash
uvicorn app.main:app --reload --port 8000
```

Backend URL:

http://localhost:8000

Interactive API documentation:

http://localhost:8000/docs

### 5. Frontend Setup

Open a second terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open:

http://localhost:5173

For local development, the frontend uses `http://localhost:8000` as its default API URL.

---

## API Endpoints

### Application Management

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/applications` | Get all applications |
| GET | `/api/applications/{id}` | Get an application |
| POST | `/api/applications` | Create an application |
| PUT | `/api/applications/{id}` | Update an application |
| DELETE | `/api/applications/{id}` | Delete an application |

### Resume Analysis

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/resume/extract` | Extract text from a PDF resume |
| POST | `/api/resume/match` | Analyze resume against a job description |

### Interview Preparation

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/interview/generate` | Generate AI interview questions |

---

## Testing

### Backend Tests

From the backend directory:

```bash
python -m pytest -q
```

### Frontend Linting

From the frontend directory:

```bash
npm run lint
```

### Frontend Production Build

```bash
npm run build
```

---

## Deployment

The application is deployed using:

- **Frontend:** Vercel
- **Backend:** Render
- **Production Database:** Neon PostgreSQL
- **AI Provider:** Google Gemini API

Live Application:

https://ai-career-intelligence-pink.vercel.app

---

## Future Improvements

- Connect saved job applications directly to the Resume Matcher.
- Add application reminders and interview scheduling.
- Add resume version management.
- Introduce more detailed career insights and analytics.
- Add user authentication and personalized accounts.
- Support additional AI-powered career recommendations.

---

## Author

**Abhinand**

Computer Science Engineering Student | Aspiring AI Engineer

GitHub: https://github.com/Abhinand23

---

## License

This project is available for educational and portfolio purposes.