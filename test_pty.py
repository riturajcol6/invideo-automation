import paramiko
from config import *

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(VPS_HOST, port=VPS_PORT, username=VPS_USER, password=VPS_PASSWORD, timeout=10)

# The most basic working format confirmed by docs:
# docker exec -it <container> openclaw message send --target <phone> --message "text"
cmd = f"docker exec -it {OPENCLAW_DOCKER_CONTAINER} openclaw message send --target +919631559349 --message \"Hello from PTY test!\""
print("Running:", cmd)

# Crucial: get_pty=True simulates a real terminal, which docker exec -it requires!
_, stdout, stderr = client.exec_command(cmd, timeout=30, get_pty=True)

out = stdout.read().decode().strip()
err = stderr.read().decode().strip()

print("OUT:", out)
print("ERR:", err)
client.close()
