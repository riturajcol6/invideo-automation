"""Try stdin passing for message."""
import paramiko
from config import VPS_HOST, VPS_PORT, VPS_USER, VPS_PASSWORD, OPENCLAW_DOCKER_CONTAINER

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(VPS_HOST, port=VPS_PORT, username=VPS_USER, password=VPS_PASSWORD, timeout=15)

# Try piping message via echo to openclaw
cmd = f"echo 'Test message via stdin' | docker exec -i {OPENCLAW_DOCKER_CONTAINER} openclaw message send --target +919631559349"
print("RUNNING:", cmd)

_, stdout, stderr = client.exec_command(cmd, timeout=30)
exit_code = stdout.channel.recv_exit_status()
print(f"Exit: {exit_code}")
print(f"Out:  {stdout.read().decode().strip()}")
print(f"Err:  {stderr.read().decode().strip()}")

client.close()
