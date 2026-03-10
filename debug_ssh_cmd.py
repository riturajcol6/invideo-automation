import paramiko
import os
import base64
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
    
    msg = "Test from debug script"
    b64_msg = base64.b64encode(msg.encode('utf-8')).decode('utf-8')
    
    test_targets = ["919631559349", "919631559349@c.us", "919631559349@s.whatsapp.net"]
    
    with open("debug_out.txt", "w") as f:
        for phone_fmt in test_targets:
            f.write(f"\n--- Testing target: {phone_fmt} ---\n")
            # Try both space and equals
            for sep in [" ", "="]:
                t_arg = f"--target{sep}{phone_fmt}"
                remote_cmd = f"MSG=$(echo '{b64_msg}' | base64 -d) && docker exec {container} openclaw message send --channel whatsapp {t_arg} --message \"$MSG\""
                f.write(f"Running: {remote_cmd}\n")
                
                stdin, stdout, stderr = client.exec_command(remote_cmd)
                
                f.write(f"STDOUT ({sep}):\n")
                out = stdout.read().decode()
                f.write(out + "\n")
                f.write(f"STDERR ({sep}):\n")
                err = stderr.read().decode()
                f.write(err + "\n")
                f.write(f"Exit Code ({sep}): {stdout.channel.recv_exit_status()}\n")



    
    client.close()
except Exception as e:
    print(f"Error: {e}")
