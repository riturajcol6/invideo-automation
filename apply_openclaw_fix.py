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
phone = os.getenv("WHATSAPP_PHONE", "919631559349")

# Format phone with + for the config
phone_fmt = f"+{phone.lstrip('+')}"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    print(f"Connecting to {vps_host}...")
    client.connect(vps_host, port=vps_port, username=vps_user, password=vps_password, timeout=10)
    
    # 1. Extract from container to VPS /tmp
    print("Extracting config from container...")
    client.exec_command(f"docker cp {container}:/data/.openclaw/openclaw.json /tmp/openclaw.json")
    
    # 2. Read from VPS /tmp
    stdin, stdout, stderr = client.exec_command("cat /tmp/openclaw.json")
    content = stdout.read().decode('utf-8')
    
    try:
        data = json.loads(content)
        print("Successfully loaded config.")
        
        # Determine the correct path to allowFrom
        # Typically under plugins.entries.whatsapp
        if "plugins" in data and "entries" in data["plugins"] and "whatsapp" in data["plugins"]["entries"]:
            wa_config = data["plugins"]["entries"]["whatsapp"]
            
            if "allowFrom" not in wa_config:
                wa_config["allowFrom"] = []
                print("Created allowFrom list.")
            
            if phone_fmt not in wa_config["allowFrom"]:
                wa_config["allowFrom"].append(phone_fmt)
                print(f"Added {phone_fmt} to allowFrom.")
            else:
                print(f"{phone_fmt} already in allowFrom.")
                
            # Ensure enabled is true
            wa_config["enabled"] = True
            
            # Serialize back to JSON
            new_content = json.dumps(data, indent=2)
            
            # 3. Write back to VPS /tmp
            print("Writing modified config back to VPS...")
            sftp = client.open_sftp()
            with sftp.open("/tmp/openclaw.json", "w") as f:
                f.write(new_content)
            sftp.close()
            
            # 4. Inject into container
            print("Injecting config back into container...")
            client.exec_command(f"docker cp /tmp/openclaw.json {container}:/data/.openclaw/openclaw.json")
            
            # 5. Restart container to apply changes
            print("Restarting container...")
            stdin, stdout, stderr = client.exec_command(f"docker restart {container}")
            print(f"Restart status: {stdout.read().decode().strip()}")
            
            print("\n✅ Config update completed successfully!")
            
        else:
            print("❌ Could not find whatsapp entry in config structure.")
            print(json.dumps(data, indent=2))
            
    except Exception as e:
        print(f"❌ JSON process error: {e}")
        print("Raw content was:", content)
    
    client.close()
except Exception as e:
    print(f"❌ SSH error: {e}")
