from whatsapp_notify import send_whatsapp_message
import logging

# Configure logging to see the output
logging.basicConfig(level=logging.INFO)

print("Attempting to send final test message...")
success = send_whatsapp_message("Final Integration Test: OpenClaw is Link is Active!")

if success:
    print("\n✅ SUCCESS! The message was sent via OpenClaw.")
else:
    print("\n❌ FAILED! Could not send message.")
