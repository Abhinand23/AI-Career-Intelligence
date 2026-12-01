# AI Career Intelligence Platform

A modern, full-stack platform designed to be your intelligent job search workspace. Built with a decoupled frontend and backend architecture to support AI-driven career workflows, job tracking, and resume intelligence.

---

## 📁 Project Structure

```text
AI-Career-Intelligence/
├── backend/               # FastAPI Python application
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py       # API entry point & health check endpoint
│   ├── requirements.txt   # Python dependencies
│   └── venv/             # Python virtual environment (ignored in git)
├── frontend/              # React + TypeScript + Vite application
│   ├── src/
│   │   ├── App.tsx       # Landing page component
│   │   ├── main.tsx      # React root mount
│   │   └── index.css     # Clean, modern CSS styling
│   ├── package.json
│   └── vite.config.ts
├── .gitignore             # Git ignore rules for node_modules, venvs, and secrets
└── README.md              # Project overview and documentation
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- **Python**: 3.10+ installed
- **Node.js**: v18+ and `npm` installed

---

### 2. Backend Setup (FastAPI)

1. Open a terminal and navigate to `backend`:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate    # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
5. Verify health check endpoint:
   - Visit: `http://localhost:8000/api/health`
   - Expected JSON response: `{"status": "running", "message": "Backend is working"}`
   - Interactive API docs (Swagger): `http://localhost:8000/docs`

---

### 3. Frontend Setup (React + TypeScript + Vite)

1. Open another terminal and navigate to `frontend`:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the Vite development server:
   ```bash
   npm run dev
   ```
4. Open the application in your browser at `http://localhost:5173`.

---

## 📌 Phase 1 Milestones (Completed)
- [x] Workspace structure setup (`frontend` and `backend`).
- [x] FastAPI backend initialized with `/api/health` endpoint.
- [x] React + TypeScript + Vite frontend initialized.
- [x] Clean landing page with welcome section.
- [x] Root documentation and `.gitignore`.
