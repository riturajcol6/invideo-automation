import paramiko
import os
from dotenv import load_dotenv

load_dotenv()

vps_host = os.getenv("VPS_HOST")
vps_port = int(os.getenv("VPS_PORT", 22))
vps_user = os.getenv("VPS_USER")
vps_password = os.getenv("VPS_PASSWORD")
container = os.getenv("OPENCLAW_DOCKER_CONTAINER")

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

def run_docker_cmd(cmd):
    full_cmd = f"docker exec {container} {cmd}"
    stdin, stdout, stderr = client.exec_command(full_cmd)
    return stdout.read().decode(), stderr.read().decode()

try:
    client.connect(vps_host, port=vps_port, username=vps_user, password=vps_password, timeout=10)
    
    print("--- Searching for JSON/YAML configs ---")
    out, _ = run_docker_cmd("find /data -name '*.json' -o -name '*.yaml'")
    print(out)
    
    print("\n--- Listing Credentials ---")
    out, _ = run_docker_cmd("ls -R /data/.openclaw/credentials")
    print(out)
    
    print("\n--- Checking for dmPolicy or allowFrom in JSON files ---")
    # Search for these strings in all json files in /data/.openclaw
    out, _ = run_docker_cmd("grep -rE 'dmPolicy|allowFrom' /data/.openclaw")
    print(out)
    
    client.close()
except Exception as e:
    print(f"Error: {e}")
