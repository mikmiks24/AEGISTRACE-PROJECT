# MOR-TECHNO-PROJECT

## Backend for TMS traceability system

The backend for the paper's **IoT-Based Internal Workflow Traceability System with AI-Powered Visual Verification** is in:

- `backend/`

It provides a FastAPI server with:

- Supabase/Postgres workflow database with SQLite fallback
- RFID staff verification endpoint
- current terminal status API
- staff assignment API
- searchable transaction and inspection history
- dashboard metrics API
- terminal/task record management
- daily, weekly, and monthly activity reports
- JSON database backup and restore
- Gemini visual analyzer endpoint

## How to run the program on Windows

### 1. Requirements

Install or confirm that you have:

- Python 3.11 or later
- Windows PowerShell or Command Prompt
- A supported browser

For ESP32 features, also install the Arduino IDE and the ESP32 board package described later in this README.

### 2. Open the project folder

Open PowerShell and change to the project folder:

```powershell
cd "D:\MOR-TECHNO PROJECT - Copy\MOR-TECHNO-PROJECT"
```

If the project is in a different folder, use that folder instead.

### 3. Create and activate the Python environment

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell prevents the activation script from running, open PowerShell as an administrator and run:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then activate it again:

```powershell
.\.venv\Scripts\Activate.ps1
```

Alternatively, activate the environment in Command Prompt:

```bat
.venv\Scripts\activate.bat
```

You should see `(.venv)` at the beginning of the PowerShell or Command Prompt line.

### 4. Configure the backend

A `backend/.env` file is already used for local configuration. Review or update it before starting the server:

```powershell
notepad .env
```

To run with the local SQLite database, keep these values:

```env
DATABASE_BACKEND=sqlite
SUPABASE_DB_URL=
TMS_DATABASE_PATH=data/tms.db
TMS_EVIDENCE_DIR=data/evidence
```

For optional Gemini image analysis, set your API key:

```env
GEMINI_API_KEY=your-real-gemini-api-key
GEMINI_MODEL=gemini-3.5-flash
```

Keep passwords and API keys in `backend/.env` only. Do not add them to Arduino code or frontend JavaScript.

To use Supabase instead of SQLite:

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

Before selecting Supabase mode, run `backend/supabase/schema.sql` in the Supabase SQL Editor and create a public or private Storage bucket named `evidence`.

### 5. Start the backend

From the `backend` folder, run:

```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Leave this terminal open while using the program. The server prints `Application startup complete` when it is ready.

### 6. Open the application

Open these addresses in a browser on the same computer:

| Page | Address |
| --- | --- |
| Dashboard | http://localhost:8000/dashboard |
| API documentation | http://localhost:8000/docs |
| Health check | http://localhost:8000/api/health |

The default prototype login is:

```text
Username: admin
Password: admin123
```

The username and password can be changed in `backend/.env` using:

```env
TMS_ADMIN_USERNAME=admin
TMS_ADMIN_PASSWORD=change-this-password
```

### 7. Restart or stop the program

To stop the server, return to the server terminal and press `Ctrl+C`.

To restart it, activate the virtual environment again if necessary, then run:

```powershell
cd "D:\MOR-TECHNO PROJECT - Copy\MOR-TECHNO-PROJECT\backend"
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Run with Docker

A `Dockerfile` is included in the project root.

### 1. Build the image

From the project root, run:

```powershell
docker build -t mor-techno-project .
```

### 2. Run with local SQLite

```powershell
docker run --name mor-techno --rm -p 8000:8000 `
  --env-file backend/.env `
  -e DATABASE_BACKEND=sqlite `
  -e SUPABASE_DB_URL= `
  -v mor-techno-data:/app/backend/data `
  mor-techno-project
```

The named volume keeps the SQLite database and evidence files between container restarts.

Open:

- Dashboard: http://localhost:8000/dashboard
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

### 3. Stop and restart the container

Stop the container:

```powershell
docker stop mor-techno
```

Restart it with the same Docker run command. Docker also automatically exposes a health check based on `/api/health`.

## Publish a live demo from GitHub

GitHub stores the project source; it does not run this FastAPI application. To share the complete dashboard, deploy the Docker app from GitHub using a Docker-compatible host, such as Render.

### 1. Push the project to GitHub

Create a GitHub repository, then run these commands from the project root in PowerShell. Replace the URL with your repository URL:

```powershell
git init
git add .
git status
```

Review the staged file list before committing. Do not stage or upload `backend/.env`, which contains private configuration and API keys. The `.gitignore` excludes it, along with virtual environments, generated scan images, and local model weights.

```powershell
git commit -m "Prepare project for deployment"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

### 2. Deploy the GitHub repository

In your hosting provider:

1. Create a new **Web Service** from your GitHub repository.
2. Select **Docker** as the runtime and use the root `Dockerfile`.
3. Configure the service to listen on port `8000` if the provider asks for a port. The container also respects the provider's `PORT` environment variable.
4. Add a persistent disk mounted at `/app/backend/data` so the SQLite database remains available after restarts.
5. Add environment variables in the host's dashboard; do not put secrets in GitHub:

   ```env
   DATABASE_BACKEND=sqlite
   SUPABASE_DB_URL=
   TMS_DATABASE_PATH=/app/backend/data/tms.db
   TMS_EVIDENCE_DIR=/app/backend/data/evidence
   TMS_ADMIN_USERNAME=admin
   TMS_ADMIN_PASSWORD=use-a-unique-strong-password
   ```

   Add `GEMINI_API_KEY` only if the demo needs AI image analysis.
6. Deploy, then share the dashboard URL ending in `/dashboard`. Check `/api/health` if the app does not load.

### Public demo safety

This prototype's record-management and backup/restore APIs are not protected by authentication. Use a separate demo deployment with no real employee, customer, or operational data, and expect visitors to be able to change or delete demo records. Do not use production API keys or database credentials. For sensitive data, add authentication and authorization before sharing the app publicly.

### Running the server on another computer or an ESP32 network

If the browser or ESP32 device is on another computer or device, start the server with `0.0.0.0` as shown above, and find the server computer's Wi-Fi IP address:

```powershell
ipconfig
```

Open the dashboard using that IP address, for example:

```text
http://192.168.1.100:8000/dashboard
```

Use the same laptop IP address in ESP32 firmware. Do not use `localhost` in ESP32 code.

## ESP32 main controller RFID firmware

The main controller firmware for the RFID reader and future TFT menu is in:

- `firmware/esp32_main_controller/esp32_main_controller.ino`

Install the **MFRC522** Arduino library before compiling this sketch.

It connects to Wi-Fi and sends RFID taps to the backend:

```text
POST /api/rfid/verify
```

If `REGISTER_UNKNOWN_CARDS` is enabled, it can enroll a new RFID card through Serial Monitor by sending:

```text
POST /api/employees
```

Backend storage:

- `employees` table: registered staff and RFID UID master list
- `terminals` table: current status and last-handled-by information

The simplified database does not keep a separate event or receive/release history
table. Existing databases are not automatically cleared, so old records remain
untouched.

Configure these values before uploading:

```cpp
const char *WIFI_SSID = "YOUR_WIFI_NAME";
const char *WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char *BACKEND_URL = "http://YOUR_LAPTOP_IP:8000";
const char *STATION_ID = "Station 1";
```

Use your laptop Wi-Fi IP for `BACKEND_URL`. Do not use `localhost` on ESP32.

MFRC522 default wiring in the sketch:

| MFRC522 pin | ESP32 pin |
| --- | --- |
| SDA / SS | GPIO 21 |
| RST | GPIO 22 |
| SCK | GPIO 18 |
| MISO | GPIO 19 |
| MOSI | GPIO 23 |
| 3.3V | 3.3V |
| GND | GND |

The TFT display will be controlled by this same main controller later. The firmware already marks where to show "Access Granted" and the task menu after RFID verification.

## ESP32-CAM setup code

This repository includes an Arduino sketch for an AI Thinker ESP32-CAM module:

- `firmware/esp32_cam_setup/esp32_cam_setup.ino`

The sketch connects the ESP32-CAM to Wi-Fi, starts a small web server, and provides:

- `/` - test page
- `/capture` - single JPEG snapshot
- `/stream` - live MJPEG stream
- `/info` - device and station information for backend traceability
- `/flash/on` and `/flash/off` - onboard flash LED control

### Requirements

- AI Thinker ESP32-CAM board
- USB-to-Serial adapter
- Arduino IDE
- ESP32 board package installed in Arduino IDE

To install the ESP32 board package:

1. Open Arduino IDE.
2. Go to **File > Preferences**.
3. Add this URL to **Additional Boards Manager URLs**:

   ```text
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```

4. Go to **Tools > Board > Boards Manager**.
5. Search for `esp32` and install the package from Espressif Systems.

### Wiring for upload

Connect the USB-to-Serial adapter to the ESP32-CAM:

| USB-to-Serial adapter | ESP32-CAM |
| --- | --- |
| 5V | 5V |
| GND | GND |
| TX | U0R |
| RX | U0T |
| GND | IO0 |

Power the ESP32-CAM from the adapter's `5V` pin or another stable 5V supply. If your adapter has a separate voltage setting for UART logic, use 3.3V serial logic for `TX` and `RX`.

`IO0` must be connected to `GND` only while uploading. After upload, disconnect `IO0` from `GND` and press the reset button.

### Arduino IDE settings

Use these common settings:

- Board: **AI Thinker ESP32-CAM**
- Upload Speed: **115200**
- Flash Frequency: **40MHz**
- Partition Scheme: **Huge APP (3MB No OTA/1MB SPIFFS)**

### How to use

1. Open `firmware/esp32_cam_setup/esp32_cam_setup.ino` in Arduino IDE.
2. Replace these values with your Wi-Fi details:

   ```cpp
   const char *WIFI_SSID = "YOUR_WIFI_NAME";
   const char *WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
   ```

3. Optional: update device labels for traceability:

   ```cpp
   const char *DEVICE_ID = "ESP32-CAM-01";
   const char *STATION_ID = "Station 1";
   ```

4. Connect `IO0` to `GND`.
5. Click **Upload** in Arduino IDE.
6. Disconnect `IO0` from `GND`.
7. Press the ESP32-CAM reset button.
8. Open **Tools > Serial Monitor** at `115200` baud.
9. Copy the printed IP address into your browser.

Example:

```text
http://192.168.1.50
```

Make sure your computer or phone is connected to the same Wi-Fi network as the ESP32-CAM.

### Backend Gemini object analyzer

Gemini object analysis runs in the backend, not on the ESP32-CAM. The ESP32-CAM only provides the image through:

```text
http://YOUR_ESP32_IP/capture
```

Keep these secrets in `backend/.env` only:

```env
GEMINI_API_KEY=your-real-gemini-api-key
SUPABASE_DB_URL=your-supabase-postgres-url
ESP32_CAPTURE_URL=http://YOUR_ESP32_IP/capture
```

Use this backend route to analyze the camera image:

```text
POST http://localhost:8000/api/visual/analyze-from-camera
```

Example request body:

```json
{
  "capture_url": "http://YOUR_ESP32_IP/capture",
  "serial_number": "PAX-007-2026",
  "station_id": "Station 1"
}
```

For automatic capture and saving to Supabase, start the backend monitor:

```text
POST http://localhost:8000/api/visual/monitor/start
```

Example request body:

```json
{
  "capture_url": "http://YOUR_ESP32_IP/capture",
  "serial_number": "PAX-007-2026",
  "station_id": "Station 1",
  "interval_seconds": 15
}
```

Use `/stream` only for viewing video in a browser. The backend uses `/capture` for AI analysis because each request returns one JPEG image that can be saved and sent to Gemini.

Do not put Gemini keys, Supabase database URLs, or Supabase service keys in Arduino code.

### Adjust video size and lag

The sketch uses a larger default frame:

```cpp
const framesize_t CAMERA_FRAME_SIZE = FRAMESIZE_VGA;
const int CAMERA_JPEG_QUALITY = 15;
const int STREAM_FRAME_DELAY_MS = 10;
```

`FRAMESIZE_VGA` is `640x480`. If the stream becomes laggy again:

1. Keep the ESP32-CAM close to the Wi-Fi router.
2. Use the `/stream` page directly instead of keeping multiple browser tabs open.
3. Make sure only one device is watching the stream.
4. Lower the image size to `320x240`:

   ```cpp
   const framesize_t CAMERA_FRAME_SIZE = FRAMESIZE_QVGA;
   ```

5. Lower JPEG quality to make smaller frames:

   ```cpp
   const int CAMERA_JPEG_QUALITY = 18;
   ```

If the stream is smooth and you want even better image quality, try:

```cpp
const int CAMERA_JPEG_QUALITY = 12;
```

Higher resolution needs stronger Wi-Fi and may add delay.

### Fix upload error: `A serial exception error occurred: Write timeout`

This error happens before the code starts running. It usually means the computer cannot reliably talk to the ESP32-CAM over the USB-to-Serial adapter.

Try these checks in order:

1. Close Serial Monitor or any other app using the same port.
2. Confirm **Tools > Port** is the USB-to-Serial adapter port.
3. Use a data USB cable, not a charge-only cable.
4. Confirm `TX` and `RX` are crossed:
   - Adapter `TX` -> ESP32-CAM `U0R`
   - Adapter `RX` -> ESP32-CAM `U0T`
5. Confirm all grounds are connected together.
6. Power the ESP32-CAM from stable 5V. Weak USB power is a common cause of timeouts.
7. Connect `IO0` to `GND` before clicking **Upload**.
8. When Arduino IDE shows `Connecting...`, press and release the ESP32-CAM reset button once.
9. If it still fails, change **Upload Speed** to `57600` or keep it at `115200`.
10. Install or update the driver for your USB-to-Serial chip:
    - CH340/CH341 driver for CH340 adapters
    - CP210x driver for CP2102 adapters

After a successful upload:

1. Disconnect `IO0` from `GND`.
2. Press reset.
3. Open Serial Monitor at `115200` baud.

### If Serial Monitor only shows boot text

Output like this means the ESP32-CAM is booting from flash:

```text
rst:0x3 (SW_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
entry 0x400805b4
```

After those lines, this sketch should print:

```text
ESP32-CAM setup sketch starting...
Initializing camera...
Camera initialized
Connecting to Wi-Fi...
```

If you only see the boot text and none of the sketch messages:

1. Make sure Serial Monitor baud is `115200`.
2. Press reset once after opening Serial Monitor.
3. Confirm `IO0` is disconnected from `GND` after upload.
4. Upload the latest sketch from this repository again.

If it stops at `Initializing camera...`, check the camera ribbon cable, select **AI Thinker ESP32-CAM**, and use a stable 5V supply.

If it keeps printing dots after `Connecting to Wi-Fi`, update `WIFI_SSID` and `WIFI_PASSWORD` in the sketch and make sure the ESP32-CAM can reach that Wi-Fi network.
