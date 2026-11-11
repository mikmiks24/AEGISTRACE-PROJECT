# TMS Traceability Backend

Python/FastAPI backend for the IoT-Based Internal Workflow Traceability System with AI-Powered Visual Verification.

The backend is the central server for:

- admin dashboard data
- RFID staff verification
- current terminal status
- staff task assignments
- inspection history
- ESP32-CAM image capture analysis through Gemini

The database uses SQLite locally by default, or Supabase/Postgres when configured. Its
core tables are `employees`, `terminals`, `assignments`, `inspection_records`,
`visual_analyses`, and their related records. Receive/release operations update the
terminal's current status; they do not create separate history logs.

## Architecture

```text
ESP32-CAM / RFID workstation
  -> sends terminal, staff, and image data

FastAPI backend
  -> stores workflow records in Supabase/Postgres or local SQLite
  -> calls Gemini with the backend API key
  -> returns dashboard and analysis results

Frontend dashboard
  -> reads records, metrics, history, and AI results from /api/*
```

Keep the Gemini API key on the backend. Do not store a real API key inside Arduino code or frontend JavaScript.

## Setup

### Recommended: Supabase database

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Create a Supabase project, then open **SQL Editor** and run:

```text
backend/supabase/schema.sql
```

In Supabase, copy your project database connection string:

1. Open **Project Settings**.
2. Go to **Database**.
3. Copy a Postgres connection string or pooler connection string.
4. Use the password you set for the Supabase database.

Edit `.env`:

```env
DATABASE_BACKEND=supabase
SUPABASE_DB_URL=postgresql://postgres.PROJECT_REF:YOUR_DB_PASSWORD@aws-0-region.pooler.supabase.com:6543/postgres?sslmode=require
SUPABASE_URL=https://PROJECT_REF.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
SUPABASE_STORAGE_BUCKET=evidence
SUPABASE_STORAGE_PUBLIC=true
GEMINI_API_KEY=your-real-gemini-api-key
ESP32_CAPTURE_URL=http://YOUR_ESP32_IP/capture
```

Use the backend server as the only code that connects to Supabase. Do not put the Supabase database password, service role key, or Gemini API key in Arduino code or frontend JavaScript.

### Supabase Storage for evidence images

To store actual captured images in Supabase:

1. In Supabase, open **Storage**.
2. Click **New bucket**.
3. Use this bucket name:

   ```text
   evidence
   ```

4. For easier frontend viewing during prototype demos, make the bucket **Public**.
5. In **Project Settings > API**, copy the project URL into:

   ```env
   SUPABASE_URL=https://PROJECT_REF.supabase.co
   ```

6. In **Project Settings > API**, copy the **service_role** key into:

   ```env
   SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
   ```

The backend uploads each captured image to:

```text
evidence/visual-analyses/YYYY-MM-DD/<generated-id>.jpg
```

The resulting public image URL is saved in the `visual_analyses.image_path` field.

If `SUPABASE_URL` or `SUPABASE_SERVICE_ROLE_KEY` is empty, the backend falls back to local storage in `backend/data/evidence`.

### Local-only fallback: SQLite

For quick local testing without Supabase, keep:

```env
DATABASE_BACKEND=sqlite
SUPABASE_DB_URL=
```

The SQLite database is created automatically at `backend/data/tms.db`.

Run the backend:

```bash
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open:

```text
http://localhost:8000/docs
```

Check the active database mode:

```text
http://localhost:8000/api/health
```

The response includes `database_backend` and `supabase_configured`.

## Main API routes

The dashboard's **Export record** and **Export log** actions download Excel
workbooks (`.xlsx`) from live API data. Inspection exports include the saved
inspection fields and honor the inspection search; terminal exports honor the
active received/released tab and its filters. The terminal table stores current
status only, so terminal exports are current-status reports, not a receive/release
event history.

### System

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Check backend, database, and Gemini configuration |
| GET | `/api/dashboard` | Dashboard metrics, charts, and recent activity |

### Authentication and RFID

| Method | Route | Purpose |
| --- | --- | --- |
| POST | `/api/auth/login` | Basic dashboard login for prototype use |
| POST | `/api/rfid/verify` | Verify staff RFID UID from the workstation |
| GET/POST | `/api/employees` | List/register employees and RFID UIDs |

RFID verification checks `employees.rfid_uid`. Verification results are returned to
the workstation and are not saved to a separate event log.

Prototype employee/RFID registration:

```bash
curl -X POST http://localhost:8000/api/employees \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ana Reyes",
    "username": "ana",
    "role": "staff",
    "rfid_uid": "A1B2C3D4"
  }'
```

### Workflow records

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/api/terminals` | Current terminal status |
| GET/POST | `/api/assignments` | Staff task assignments |
| GET/POST | `/api/inspection-records` | Inspection/checklist records |
| POST | `/api/transaction` | Update a terminal's receive, release, or processing status |

Every list route supports `?q=searchText`.

### Gemini visual verification

Upload an image from a browser, phone, or ESP32 client:

```bash
curl -X POST http://localhost:8000/api/visual/analyze \
  -F "file=@sample-terminal.jpg" \
  -F "serial_number=PAX-007-2026" \
  -F "station_id=Station 1"
```

Ask the backend to fetch the latest still image from the ESP32-CAM `/capture` endpoint:

```bash
curl -X POST http://localhost:8000/api/visual/analyze-from-camera \
  -H "Content-Type: application/json" \
  -d '{
    "capture_url": "http://YOUR_ESP32_IP/capture",
    "serial_number": "PAX-007-2026",
    "station_id": "Station 1"
  }'
```

The response includes:

- Gemini result text
- parsed JSON result when Gemini returns valid JSON
- recommended status such as `completed`, `defect`, `missing`, or `review`
- saved evidence image path

### Automatic capture monitor

The ESP32-CAM is not connected to Gemini through the live stream. The backend uses the still-image endpoint:

```text
http://YOUR_ESP32_IP/capture
```

Use `/stream` only for human viewing in a browser. Use `/capture` for backend analysis and storage.

To automatically capture and analyze every few seconds:

```bash
curl -X POST http://localhost:8000/api/visual/monitor/start \
  -H "Content-Type: application/json" \
  -d '{
    "capture_url": "http://YOUR_ESP32_IP/capture",
    "serial_number": "PAX-007-2026",
    "station_id": "Station 1",
    "interval_seconds": 15
  }'
```

The backend will:

1. Fetch a JPEG from the ESP32-CAM `/capture` endpoint.
2. Send the image to Gemini.
3. Save the image evidence path and Gemini result in `visual_analyses`.
4. Repeat until stopped.

Check monitor status:

```bash
curl http://localhost:8000/api/visual/monitor/status
```

Stop automatic capture:

```bash
curl -X POST http://localhost:8000/api/visual/monitor/stop
```

For a short test run, use `max_cycles`:

```json
{
  "capture_url": "http://YOUR_ESP32_IP/capture",
  "serial_number": "PAX-007-2026",
  "station_id": "Station 1",
  "interval_seconds": 15,
  "max_cycles": 3
}
```

## Frontend integration

Your current frontend has hard-coded table rows and metric values. Replace those static values with calls to:

- `/api/dashboard` for metric cards, charts, and recent activity
- `/api/terminals` for current terminal status
- `/api/assignments` for the task table
- `/api/inspection-records` for inspection history
- `/api/visual/analyze-from-camera` for the Gemini analyzer button
- `/api/visual/monitor/start`, `/status`, and `/stop` for automatic camera analysis

Example:

```js
const API_BASE = "http://localhost:8000";

async function loadDashboard() {
  const response = await fetch(`${API_BASE}/api/dashboard`);
  const dashboard = await response.json();
  console.log(dashboard.metrics);
}
```

## Prototype login

Default local login:

```text
username: admin
password: admin123
```

Change these in `.env` for demos:

```env
TMS_ADMIN_USERNAME=admin
TMS_ADMIN_PASSWORD=change-this-password
```
