"""
test_openclaw.py
────────────────
Quick connectivity test for the OpenClaw WhatsApp gateway.

Run:
    python test_openclaw.py

It will:
  1. Print your current OpenClaw config from .env
  2. Ping the Gateway HTTP API and show the response
  3. (Optional) Send a real test WhatsApp message if you pass --send
"""

import sys
import requests
from config import (
    OPENCLAW_GATEWAY_URL,
    OPENCLAW_API_KEY,
    OPENCLAW_DOCKER_CONTAINER,
    WHATSAPP_PHONE,
)


def print_config():
    print("\n── OpenClaw Config ─────────────────────────────────────")
    print(f"  OPENCLAW_GATEWAY_URL      = {OPENCLAW_GATEWAY_URL}")
    print(f"  OPENCLAW_API_KEY          = {'(set)' if OPENCLAW_API_KEY and OPENCLAW_API_KEY != 'PASTE_YOUR_GATEWAY_TOKEN_HERE' else '❌ NOT SET'}")
    print(f"  OPENCLAW_DOCKER_CONTAINER = {OPENCLAW_DOCKER_CONTAINER}")
    print(f"  WHATSAPP_PHONE            = {WHATSAPP_PHONE}")
    print("────────────────────────────────────────────────────────\n")


def check_token():
    if not OPENCLAW_API_KEY or OPENCLAW_API_KEY == "PASTE_YOUR_GATEWAY_TOKEN_HERE":
        print("❌  OPENCLAW_API_KEY is not set in .env!")
        print("    Steps to get it:")
        print("    1. Go to Hostinger → Docker Manager")
        print("    2. Find 'openclaw-a0bi' → click 'Gateway token'")
        print("    3. Copy the token and paste it into .env as OPENCLAW_API_KEY=<the token>")
        return False
    return True


def ping_gateway():
    """Try to reach the OpenClaw gateway and list connected devices."""
    print(f"🔌  Pinging {OPENCLAW_GATEWAY_URL} ...")

    headers = {"Content-Type": "application/json"}
    if OPENCLAW_API_KEY and OPENCLAW_API_KEY != "PASTE_YOUR_GATEWAY_TOKEN_HERE":
        headers["Authorization"] = f"Bearer {OPENCLAW_API_KEY}"

    # Try to hit the root or a known health/status endpoint
    endpoints_to_try = [
        "/api/devices",
        "/api/health",
        "/health",
        "/",
    ]

    for ep in endpoints_to_try:
        url = f"{OPENCLAW_GATEWAY_URL.rstrip('/')}{ep}"
        try:
            resp = requests.get(url, headers=headers, timeout=10)
            print(f"  GET {ep}  →  HTTP {resp.status_code}")
            if resp.status_code in (200, 201):
                print(f"  ✅  Gateway is REACHABLE!")
                try:
                    print(f"  Response: {resp.json()}")
                except Exception:
                    print(f"  Response (text): {resp.text[:300]}")
                return True
            else:
                print(f"  Response: {resp.text[:200]}")
        except requests.exceptions.ConnectionError:
            print(f"  ❌  Could not connect to {url}")
            break
        except Exception as e:
            print(f"  ⚠️  Error on {ep}: {e}")

    print("\n  ❌  Gateway is NOT reachable. Check:")
    print("      - VPS firewall (port 54053 open?)")
    print("      - OpenClaw container is running (check Hostinger Docker Manager)")
    print("      - OPENCLAW_GATEWAY_URL is correct in .env")
    return False


def send_test_message():
    """Send a real 'test' WhatsApp message via the gateway."""
    if not WHATSAPP_PHONE:
        print("❌  WHATSAPP_PHONE not set in .env")
        return

    phone = f"+{WHATSAPP_PHONE.lstrip('+')}"
    message = "🤖 InVideo Automation ↔ OpenClaw test successful! Your pipeline is connected."

    print(f"\n📲  Sending test WhatsApp to {phone} ...")

    headers = {"Content-Type": "application/json"}
    if OPENCLAW_API_KEY and OPENCLAW_API_KEY != "PASTE_YOUR_GATEWAY_TOKEN_HERE":
        headers["Authorization"] = f"Bearer {OPENCLAW_API_KEY}"

    payload = {
        "channel": "whatsapp",
        "target": phone,
        "message": message,
    }
    url = f"{OPENCLAW_GATEWAY_URL.rstrip('/')}/api/message/send"

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=15)
        print(f"  HTTP {resp.status_code}")
        if resp.status_code in (200, 201, 202):
            print("  ✅  Message sent successfully!")
        else:
            print(f"  ❌  Failed: {resp.text[:300]}")
    except requests.exceptions.ConnectionError:
        print(f"  ❌  Could not connect to gateway")
    except Exception as e:
        print(f"  ⚠️  Error: {e}")


if __name__ == "__main__":
    print_config()

    if not check_token():
        sys.exit(1)

    reachable = ping_gateway()

    if "--send" in sys.argv:
        if reachable:
            send_test_message()
        else:
            print("\n⚠️  Gateway not reachable — skipping test message send.")
    else:
        if reachable:
            print("\n💡  To send a real test WhatsApp, run:")
            print("    python test_openclaw.py --send\n")
