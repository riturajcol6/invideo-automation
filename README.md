# InVideo Automation — Setup & Run Guide

## 📁 Project Structure

```
invideo-automation/
├── main.py                  ← Entry point (run this)
├── config.py                ← All settings (reads from .env)
├── gdrive_watcher.py        ← Google Drive polling
├── invideo_bot.py           ← Playwright automation for InVideo
├── whatsapp_notify.py       ← WhatsApp notifications
├── requirements.txt         ← Python dependencies
├── .env.example             ← Template — copy to .env and fill in
├── service_account.json     ← (You create this — see Step 2)
├── processed_file_ids.json  ← Auto-created: tracks processed scripts
├── browser_profile/         ← Auto-created: stores login session
└── invideo_log.txt          ← Auto-created: run logs
```

---

## ⚙️ One-Time Setup

### Step 1 — Install Python dependencies

```bash
cd invideo-automation
pip install -r requirements.txt
playwright install chromium
```

### Step 2 — Google Drive Service Account (Free)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project → **APIs & Services** → **Enable API**
3. Search **Google Drive API** → Enable it
4. Go to **Credentials** → **Create Credentials** → **Service Account**
5. Give it any name → Create → Download the **JSON key**
6. Rename the downloaded file to `service_account.json`, place it in this folder
7. Open your **"Video Scripts"** Google Drive folder
8. Click **Share** → paste the service account email (from the JSON) → give **Viewer** access

### Step 3 — Get your Google Drive Folder ID

Open your "Video Scripts" folder in browser.  
Copy the ID from the URL:
```
https://drive.google.com/drive/folders/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs19eGd
                                        ↑ THIS IS YOUR FOLDER ID
```

### Step 4 — Configure your .env

```bash
cp .env.example .env
```

Open `.env` and fill in:

```ini
INVIDEO_EMAIL=your_email@gmail.com
INVIDEO_PASSWORD=your_invideo_password
WHATSAPP_PHONE=91XXXXXXXXXX        # No + sign
GDRIVE_FOLDER_ID=your_folder_id
GOOGLE_SERVICE_ACCOUNT_JSON=service_account.json
POLL_INTERVAL_SECONDS=300          # 300 = every 5 minutes
HEADLESS=false                     # false = you see the browser
```

### Step 5 — First WhatsApp Web login (one-time)

Open WhatsApp Web manually in Chrome and scan the QR code.  
The session is saved in `browser_profile/` and persists between runs.

---

## ▶️ Running the Bot

```bash
python main.py
```

The bot will:
- Check Google Drive every 5 minutes
- When a new `.doc` / `.docx` appears → open InVideo → paste script → generate
- Send you a WhatsApp notification
- Log everything to `invideo_log.txt`

---

## 🖥️ Running on a VPS (background, always-on)

### Using `screen` (Linux VPS):
```bash
screen -S invideo
python main.py
# Press Ctrl+A then D to detach
# Reconnect with: screen -r invideo
```

### Using `pm2`:
```bash
pip install pm2
pm2 start main.py --name invideo-bot --interpreter python3
pm2 save
pm2 startup
```

### Windows Task Scheduler:
1. Search "Task Scheduler" → Create Basic Task
2. Trigger: At startup / On a schedule
3. Action: Run `python C:\path\to\invideo-automation\main.py`

---

## 🔍 Troubleshooting

| Problem | Fix |
|---|---|
| `service_account.json` error | Re-download from Google Cloud Console |
| InVideo login fails | Set `HEADLESS=false` and watch what happens |
| Script box not found | InVideo updated their UI — check `invideo_bot.py` selectors |
| WhatsApp not sending | Make sure WhatsApp Web is logged in (scan QR once) |
| `processed_file_ids.json` missing | It's auto-created on first run — normal |

---

## 📋 Log Format (`invideo_log.txt`)

```
[2026-03-10 02:30:00] | STARTED    | My Script Title | chars=2450
[2026-03-10 02:31:15] | SUCCESS    | My Script Title | whatsapp_sent=True
```
