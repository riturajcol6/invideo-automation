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

try:
    client.connect(vps_host, port=vps_port, username=vps_user, password=vps_password, timeout=10)
    
    # Create the test script content
    vps_test_script = f"""
import subprocess
import json

def run_cmd(cmd):
    print(f"\\n--- Running: {{cmd}} ---")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print(f"Exit Code: {{result.returncode}}")
    print(f"STDOUT: {{result.stdout}}")
    print(f"STDERR: {{result.stderr}}")
    return result.returncode == 0

formats = [
    'openclaw message send --channel whatsapp --target +919631559349 --message "Test 1"',
    'openclaw message send --channel whatsapp --target 919631559349 --message "Test 2"',
    'openclaw message send --channel whatsapp --target 919631559349@s.whatsapp.net --message "Test 3"',
    'openclaw message send --channel whatsapp --target 919631559349@c.us --message "Test 4"',
    'openclaw --version',
]

for cmd in formats:
    full_cmd = f'docker exec {container} {{cmd}}'
    run_cmd(full_cmd)
"""
    
    # Use SFTP to upload the file
    sftp = client.open_sftp()
    with sftp.open("test_openclaw_vps.py", "w") as f:
        f.write(vps_test_script)
    sftp.close()
    
    # Now run it
    stdin, stdout, stderr = client.exec_command("python3 test_openclaw_vps.py")
    print(stdout.read().decode())
    print(stderr.read().decode())
    
    client.close()
except Exception as e:
    print(f"Error: {e}")
