import paramiko
from config import *

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(VPS_HOST, port=VPS_PORT, username=VPS_USER, password=VPS_PASSWORD, timeout=10)

targets = [
    "--target=+919631559349",
    "--target=919631559349",
    "--target=919631559349@s.whatsapp.net",
    "--target +919631559349@s.whatsapp.net"
]

for t in targets:
    cmd = f"docker exec -it {OPENCLAW_DOCKER_CONTAINER} openclaw message send --channel whatsapp {t} --message \"Test {t}\""

    print("Testing:", t)
    _, stdout, stderr = client.exec_command(cmd, timeout=30, get_pty=True)
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    if "Requires target" not in out and "Requires target" not in err:
        print(f"SUCCESS with {t}! Out: {out}")
    else:
        print(f"Failed with {t}")

client.close()
