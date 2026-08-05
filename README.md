# Transpo: Institutional Transit & Mobility Management System

**Transpo** is a centralized transit information platform developed to streamline mobility and logistics for the Indian Institute of Information Technology Kottayam (IIITK) community. It addresses the challenge of fragmented local transportation data by providing a unified, reliable interface for bus schedules, auto-rickshaw availability, and commercial cab services in the campus vicinity.

Designed with data integrity and user engagement in mind, the platform incorporates a crowdsourced validation model that allows authenticated users to submit real-time schedule corrections. These submissions undergo administrative verification, ensuring high data accuracy while incentivizing community participation through a reputation scoring system.

## 🚀 Core Capabilities
* **Dynamic Schedule Management:** Provides comprehensive, up-to-date routing and timing data for both state-run (KSRTC) and private bus networks operating across key transit nodes.
* **Verified Mobility Directory:** Maintains an actively curated registry of local auto-rickshaws and commercial cab services.
* **Crowdsourced Data Validation:** Features an integrated feedback loop where end-users can report schedule deviations, dynamically updating the central database upon admin approval.
* **Secure Role-Based Access Control (RBAC):** Implements strict authentication protocols utilizing institutional credentials for Students, Faculty, and System Administrators.

## 🏗️ Technical Architecture
* **Frontend:** React.js, Vite, React Router
* **Backend API:** FastAPI (Python)
* **Data Persistence:** SQLite, SQLAlchemy ORM
* **Security & Auth:** JSON Web Tokens (JWT)

## 💻 Local Development Setup

### 1. Backend (FastAPI) Setup
Navigate to the backend directory and set up the Python virtual environment:
```bash
cd backend
python -m venv venv
```

Activate the virtual environment:
* **Windows (PowerShell):** `.\venv\Scripts\Activate.ps1`
* **macOS/Linux:** `source venv/bin/activate`

Install dependencies and start the server:
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
The backend API will run on `http://localhost:8000`.

### 2. Frontend (Vite/React) Setup
Open a new terminal, navigate to the web directory, install dependencies, and start the development server:
```bash
cd web
npm install
npm run dev
```
The frontend application will be available at `http://localhost:5173`.
