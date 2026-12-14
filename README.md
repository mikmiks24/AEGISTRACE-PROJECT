MOR-TECHNO-PROJECT

Backend for TMS Traceability System

The backend for the IoT-Based Internal Workflow Traceability System with AI-Powered Visual Verification is located in:
backend/

It provides a FastAPI server with:
Supabase/Postgres workflow database with local SQLite fallback
RFID staff verification, terminal/assignment management, and transaction/inspection history
Dashboard metrics, daily/weekly/monthly reports, and JSON database backup/restore
Visual analysis via Gemini (/api/visual/analyze and /api/visual/analyze-from-camera)

How to Run on Windows

1. Requirements
Python 3.11 or later, Windows PowerShell or Command Prompt, and a supported browser.

2. Create and Activate the Virtual Environment
cd "D:\MOR-TECHNO PROJECT - Copy\MOR-TECHNO-PROJECT\backend"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

(In Command Prompt, use .venv\Scripts\activate.bat. If PowerShell blocks activation, run Set-ExecutionPolicy -Scope CurrentUser RemoteSigned as Administrator.)

3. Configure backend/.env
Review or edit backend/.env before starting the server:
notepad .env

Local SQLite mode:
DATABASE_BACKEND=sqlite
SUPABASE_DB_URL=
TMS_DATABASE_PATH=data/tms.db
TMS_EVIDENCE_DIR=data/evidence

Optional Supabase mode (run backend/supabase/schema.sql in Supabase SQL Editor and create the evidence bucket first):
DATABASE_BACKEND=supabase
SUPABASE_DB_URL=postgresql://postgres.PROJECT_REF:YOUR_DB_PASSWORD@aws-0-region.pooler.supabase.com:6543/postgres?sslmode=require
SUPABASE_URL=https://PROJECT_REF.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
SUPABASE_STORAGE_BUCKET=evidence
SUPABASE_STORAGE_PUBLIC=true

Optional Gemini and login settings:
GEMINI_API_KEY=your-real-gemini-api-key
GEMINI_MODEL=gemini-3.5-flash
TMS_ADMIN_USERNAME=admin
TMS_ADMIN_PASSWORD=admin123

Keep secrets in backend/.env only.

4. Start and Stop the Server
From backend/, run:
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Press Ctrl+C in the terminal to stop the server.

5. Open the Application
Dashboard: http://localhost:8000/dashboard
API documentation: http://localhost:8000/docs
Health check: http://localhost:8000/api/health

(To access from another device on the same network, check the host IP with ipconfig and use http://<HOST_IP>:8000/dashboard instead of localhost.)

Run with Docker

From the project root:
docker build -t mor-techno-project .
docker run --name mor-techno --rm -p 8000:8000 --env-file backend/.env -e DATABASE_BACKEND=sqlite -e SUPABASE_DB_URL= -v mor-techno-data:/app/backend/data mor-techno-project

Stop with:
docker stop mor-techno

Publish a Live Demo from GitHub

Push the repository to GitHub (excluding backend/.env, virtual environments, scan outputs, and model weights via .gitignore):
git init
git add .
git commit -m "Prepare project for deployment"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main

Deploy the Docker image on a Docker-compatible host (such as Render) using port 8000, a persistent volume at /app/backend/data, and environment variables configured in the host dashboard. Do not expose real production data or secrets on public demo instances.

Firmware Reference

RFID main controller sketch: firmware/esp32_main_controller/esp32_main_controller.ino (MFRC522 SPI pins: SDA/SS=GPIO 21, RST=GPIO 22, SCK=GPIO 18, MISO=GPIO 19, MOSI=GPIO 23, 3.3V, GND; sends taps to /api/rfid/verify).
Camera module sketch: firmware/esp32_cam_setup/esp32_cam_setup.ino (provides /capture and /stream; backend visual analysis runs via /api/visual/analyze-from-camera and /api/visual/monitor/start).
```[cite: 50]

Would you like to trim anything else out of this version, or move on to another section of the manual?
