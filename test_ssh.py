"""Quick SSH test — connects to VPS and lists Docker containers, then sends test WhatsApp."""
import paramiko
from config import VPS_HOST, VPS_PORT, VPS_USER, VPS_PASSWORD, OPENCLAW_DOCKER_CONTAINER, WHATSAPP_PHONE

print(f"\nConnecting to {VPS_USER}@{VPS_HOST}:{VPS_PORT} ...")

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(VPS_HOST, port=VPS_PORT, username=VPS_USER, password=VPS_PASSWORD, timeout=15)

print("SSH connected!")

# 1. List containers
_, stdout, _ = client.exec_command("docker ps --format '{{.Names}}'", timeout=10)
containers = stdout.read().decode().strip()
print(f"Running containers:\n{containers}\n")

# 2. Check openclaw CLI is available
_, stdout, stderr = client.exec_command(f"docker exec {OPENCLAW_DOCKER_CONTAINER} openclaw --version 2>&1", timeout=10)
version_out = stdout.read().decode().strip()
version_err = stderr.read().decode().strip()
print(f"OpenClaw version check: {version_out or version_err}\n")

# 3. Send a test WhatsApp message
phone = f"+{WHATSAPP_PHONE.lstrip('+')}"
message = "Test from InVideo Automation! OpenClaw connected successfully."
cmd = f'docker exec {OPENCLAW_DOCKER_CONTAINER} openclaw message send --target "{phone}" --message "{message}"'
print(f"Sending WhatsApp to {phone} ...")
_, stdout, stderr = client.exec_command(cmd, timeout=30)
exit_code = stdout.channel.recv_exit_status()
out = stdout.read().decode().strip()
err = stderr.read().decode().strip()
print(f"Exit code: {exit_code}")
print(f"Output:    {out}")
print(f"Stderr:    {err}")

client.close()
print("\nDone!")
