"""
whatsapp_notify.py
──────────────────
Sends WhatsApp messages via your Docker-hosted OpenClaw instance on Hostinger VPS.

Primary Strategy: Paramiko SSH -> docker exec openclaw CLI with Base64 encoded message
to avoid all shell quoting bugs.
"""
import logging
import urllib.parse
import webbrowser
import base64
from typing import Optional

from config import (
    WHATSAPP_PHONE,
    OPENCLAW_DOCKER_CONTAINER,
    VPS_HOST,
    VPS_PORT,
    VPS_USER,
    VPS_SSH_KEY,
    VPS_PASSWORD,
)

logger = logging.getLogger(__name__)


def _format_phone(phone: str) -> str:
    """Ensure phone has a leading + for OpenClaw CLI."""
    phone = phone.strip().lstrip("+")
    return f"+{phone}"


def _send_via_ssh_base64(phone: str, message: str) -> bool:
    """
    Use paramiko to SSH into the Hostinger VPS and run OpenClaw CLI.
    Passes the message via base64 decoding to completely bypass bash quoting issues:
      echo "<base64>" | base64 -d | xargs -0 -I {} docker exec openclaw-a5bi-openclaw-1 openclaw message send --target <phone> --message "{}"
    """
    if not VPS_HOST or not VPS_USER:
        return False

    try:
        import paramiko
    except ImportError:
        return False

    # Base64 encode the message so bash never sees the raw quotes/spaces
    b64_msg = base64.b64encode(message.encode('utf-8')).decode('utf-8')
    # OpenClaw WhatsApp channel expects the phone WITHOUT a '+' sign!
    phone_fmt = phone.strip().lstrip("+")
    
    # Send the base64, decode it on the VPS into a bash variable, and inject it securely
    # (OpenClaw syntax: openclaw message send --channel whatsapp --target <phone> --message "TEXT")
    remote_cmd = f"MSG=$(echo '{b64_msg}' | base64 -d) && docker exec {OPENCLAW_DOCKER_CONTAINER} openclaw message send --channel whatsapp --target '{phone_fmt}' --message \"$MSG\""


    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        connect_kwargs = dict(hostname=VPS_HOST, port=VPS_PORT, username=VPS_USER, timeout=20)
        
        if VPS_SSH_KEY:
            connect_kwargs["key_filename"] = VPS_SSH_KEY
        elif VPS_PASSWORD:
            connect_kwargs["password"] = VPS_PASSWORD
            
        client.connect(**connect_kwargs)
        _, stdout, stderr = client.exec_command(remote_cmd, timeout=30)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode().strip()
        err = stderr.read().decode().strip()
        client.close()

        if exit_code == 0:
            logger.info("Sent via SSH (Base64) -> docker exec openclaw CLI")
            return True
        else:
            logger.warning(f"SSH openclaw failed (rc={exit_code}): {err[:300]}")
            return False
            
    except Exception as e:
        logger.warning(f"SSH error: {e}")
        return False


def _send_via_wa_me(phone: str, message: str) -> bool:
    try:
        encoded = urllib.parse.quote(message)
        url = f"https://wa.me/{phone.lstrip('+')}?text={encoded}"
        webbrowser.open(url)
        logger.info("Opened wa.me link in browser (fallback).")
        return True
    except Exception as e:
        logger.warning(f"wa.me fallback failed: {e}")
        return False


def send_whatsapp_message(message: str, phone: Optional[str] = None) -> bool:
    target = phone or WHATSAPP_PHONE
    if not target:
        logger.warning("WHATSAPP_PHONE not set — skipping notification.")
        return False

    logger.info(f"Sending WhatsApp to {_format_phone(target)} via OpenClaw SSH...")

    # 1. SSH (paramiko + base64) [primary]
    if _send_via_ssh_base64(target, message):
        return True

    # 2. wa.me browser fallback
    if _send_via_wa_me(target, message):
        return True

    logger.error("All WhatsApp delivery methods failed.")
    return False
