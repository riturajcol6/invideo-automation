import paramiko
from config import *
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(VPS_HOST, port=VPS_PORT, username=VPS_USER, password=VPS_PASSWORD, timeout=15)

_, out, err = client.exec_command(f"docker exec {OPENCLAW_DOCKER_CONTAINER} openclaw --help", timeout=15)
with open("openclaw_help.txt", "w", encoding="utf-8") as f:
    f.write(out.read().decode())

_, out, err = client.exec_command(f"docker exec {OPENCLAW_DOCKER_CONTAINER} openclaw message --help", timeout=15)
with open("openclaw_message_help.txt", "w", encoding="utf-8") as f:
    f.write(out.read().decode())
    
client.close()
