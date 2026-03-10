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
phone = "919631559349"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    client.connect(vps_host, port=vps_port, username=vps_user, password=vps_password, timeout=10)
    
    # Create the config content
    allow_config = {
        "version": 1,
        "allowFrom": [
            phone,
            f"+{phone}"
        ]
    }
    content = json.dumps(allow_config, indent=2)
    
    print("Creating whatsapp-default-allowFrom.json...")
    # Use sftp to upload to /tmp
    sftp = client.open_sftp()
    with sftp.open("/tmp/whatsapp-default-allowFrom.json", "w") as f:
        f.write(content)
    sftp.close()
    
    # Copy into container
    dest_path = "/data/.openclaw/credentials/whatsapp-default-allowFrom.json"
    client.exec_command(f"docker cp /tmp/whatsapp-default-allowFrom.json {container}:{dest_path}")
    
    # Restart
    print("Restarting container...")
    client.exec_command(f"docker restart {container}")
    
    client.close()
    print("✅ Authorization file created and container restarted.")
except Exception as e:
    print(f"❌ Error: {e}")
