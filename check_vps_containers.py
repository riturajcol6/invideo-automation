import paramiko
import os
from dotenv import load_dotenv

load_dotenv()

vps_host = os.getenv("VPS_HOST")
vps_port = int(os.getenv("VPS_PORT", 22))
vps_user = os.getenv("VPS_USER")
vps_password = os.getenv("VPS_PASSWORD")

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    print(f"Connecting to {vps_host}...")
    client.connect(vps_host, port=vps_port, username=vps_user, password=vps_password, timeout=10)
    print("Connected! Running 'docker ps'...")
    stdin, stdout, stderr = client.exec_command("docker ps --format '{{.Names}}'")
    containers = stdout.read().decode().strip().split('\n')
    print("Running containers:")
    for c in containers:
        print(f" - {c}")
    client.close()
except Exception as e:
    print(f"Error: {e}")
