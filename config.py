"""
config.py — Centralized configuration loaded from .env
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── InVideo ──────────────────────────────────────────────────
INVIDEO_EMAIL    = os.getenv("INVIDEO_EMAIL", "")
INVIDEO_PASSWORD = os.getenv("INVIDEO_PASSWORD", "")
INVIDEO_URL      = "https://ai.invideo.io"

# ── WhatsApp ──────────────────────────────────────────────────
WHATSAPP_PHONE   = os.getenv("WHATSAPP_PHONE", "")

# ── OpenClaw Docker Integration ─────────────────────────────
# OpenClaw Gateway URL (web UI / API)
OPENCLAW_GATEWAY_URL      = os.getenv("OPENCLAW_GATEWAY_URL", "http://localhost:18789")
OPENCLAW_API_KEY          = os.getenv("OPENCLAW_API_KEY", "")   # leave blank if none
# Docker container name (from: docker ps --format '{{.Names}}')
OPENCLAW_DOCKER_CONTAINER = os.getenv("OPENCLAW_DOCKER_CONTAINER", "openclaw-a0bi")

# ── Hostinger VPS SSH ────────────────────────────────
# Used to SSH into VPS and run: docker exec openclaw-a0bi openclaw message send ...
VPS_HOST    = os.getenv("VPS_HOST", "72.61.253.131")
VPS_PORT    = int(os.getenv("VPS_PORT", "22"))
VPS_USER    = os.getenv("VPS_USER", "root")
VPS_SSH_KEY = os.getenv("VPS_SSH_KEY", "")   # path to your private key file (.pem / id_rsa)
VPS_PASSWORD = os.getenv("VPS_PASSWORD", "")  # root password (used if no SSH key)

# ── Google Drive ──────────────────────────────────────────────
GDRIVE_FOLDER_ID           = os.getenv("GDRIVE_FOLDER_ID", "")
GOOGLE_SERVICE_ACCOUNT_JSON = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "service_account.json")

# ── Script ────────────────────────────────────────────────────
POLL_INTERVAL_SECONDS = int(os.getenv("POLL_INTERVAL_SECONDS", "300"))
LOG_FILE              = os.getenv("LOG_FILE", "invideo_log.txt")
PROCESSED_IDS_FILE    = "processed_file_ids.json"

# ── Playwright ────────────────────────────────────────────────
BROWSER_TYPE = os.getenv("BROWSER_TYPE", "chromium")
HEADLESS     = os.getenv("HEADLESS", "false").lower() == "true"

# ── Platform ──────────────────────────────────────────────────
VIDEO_PLATFORM = "Instagram Reels"
