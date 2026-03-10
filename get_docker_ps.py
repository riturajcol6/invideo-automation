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
    client.connect(vps_host, port=vps_port, username=vps_user, password=vps_password, timeout=10)
    stdin, stdout, stderr = client.exec_command("docker ps")
    print(stdout.read().decode())
    client.close()
except Exception as e:
    print(f"Error: {e}")
