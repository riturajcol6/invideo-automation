"""
main.py
───────
Orchestrator — runs every POLL_INTERVAL_SECONDS seconds.

Loop:
  1. Poll Google Drive for new .doc/.docx scripts
  2. For each new script → run InVideo automation
  3. Send WhatsApp notification
  4. Log everything to invideo_log.txt
"""

import logging
import sys
import time
from datetime import datetime

from config import POLL_INTERVAL_SECONDS, LOG_FILE
from gdrive_watcher import get_new_scripts
from invideo_bot import create_invideo_video
from whatsapp_notify import send_whatsapp_message

# ── Logging setup ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  [%(levelname)s]  %(name)s  —  %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("main")


# ── Log helpers ───────────────────────────────────────────────
def _log_entry(title: str, status: str, details: str = ""):
    """Append a structured line to invideo_log.txt."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] | {status.upper():10s} | {title} | {details}"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


# ── Main processing function ──────────────────────────────────
def process_script(script: dict):
    title   = script["name"]
    content = script["content"]

    logger.info(f"━━━ Processing: {title} ━━━")
    _log_entry(title, "STARTED", f"chars={len(content)}")

    # 1️⃣  Run InVideo automation
    success = create_invideo_video(title, content)

    if success:
        status  = "SUCCESS"
        wa_msg  = f"✅ Video generation started for: *{title}*\n🕑 {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    else:
        status  = "FAILED"
        wa_msg  = f"❌ InVideo automation FAILED for: *{title}*\nCheck invideo_log.txt for details."

    # 2️⃣  Send WhatsApp notification
    wa_sent = send_whatsapp_message(wa_msg)
    _log_entry(title, status, f"whatsapp_sent={wa_sent}")

    logger.info(f"━━━ Done: {title} | {status} ━━━\n")


# ── Main polling loop ─────────────────────────────────────────
def run_loop():
    logger.info("╔══════════════════════════════════════════╗")
    logger.info("║  InVideo Automation — Polling Loop Start  ║")
    logger.info(f"║  Interval: every {POLL_INTERVAL_SECONDS}s               ║")
    logger.info("╚══════════════════════════════════════════╝\n")

    while True:
        logger.info(f"🔍 Checking Google Drive for new scripts... [{datetime.now().strftime('%H:%M:%S')}]")

        try:
            new_scripts = get_new_scripts()

            if not new_scripts:
                logger.info("No new scripts found. Sleeping...\n")
            else:
                logger.info(f"Found {len(new_scripts)} new script(s)!")
                for script in new_scripts:
                    process_script(script)

        except KeyboardInterrupt:
            logger.info("Interrupted by user. Shutting down gracefully.")
            break
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}", exc_info=True)
            _log_entry("SYSTEM", "ERROR", str(e))

        logger.info(f"💤 Next check in {POLL_INTERVAL_SECONDS // 60} min {POLL_INTERVAL_SECONDS % 60}s...\n")
        time.sleep(POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    run_loop()
