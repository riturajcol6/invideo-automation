import paramiko
import os
import json
from dotenv import load_dotenv

load_dotenv()

vps_host = os.getenv("VPS_HOST")
vps_port = int(os.getenv("VPS_PORT", 22))
vps_user = os.getenv("VPS_USER")
vps_password = os.getenv("VPS_PASSWORD")
container = os.getenv("OPENCLAW_DOCKER_CONTAINER")

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    client.connect(vps_host, port=vps_port, username=vps_user, password=vps_password, timeout=10)
    
    # Use docker cp to get the file to the host /tmp, then read it
    client.exec_command(f"docker cp {container}:/data/.openclaw/openclaw.json /tmp/openclaw.json")
    stdin, stdout, stderr = client.exec_command("cat /tmp/openclaw.json")
    content = stdout.read().decode('utf-8')
    
    try:
        data = json.loads(content)
        print(json.dumps(data, indent=2))
    except Exception as e:
        print("Failed to parse JSON")
        print(content)
    
    client.close()
except Exception as e:
    print(f"Error: {e}")
