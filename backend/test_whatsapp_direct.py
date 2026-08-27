import os
import sys
import httpx
from dotenv import load_dotenv

# Ensure stdout handles UTF-8 on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# Load env variables from backend directory or root
load_dotenv()

token = os.getenv("WHATSAPP_API_TOKEN")
phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")

print("=== WhatsApp Configuration Test ===")
print(f"Phone Number ID: {phone_number_id}")
print(f"Token (First 20 chars): {token[:20] if token else 'NOT FOUND'}...")

if not token or not phone_number_id:
    print("[ERROR] Missing credentials in .env")
    sys.exit(1)

# Check target phone from CLI argument or prompt
target_phone = sys.argv[1] if len(sys.argv) > 1 else None

if not target_phone:
    print("\n[INFO] Usage: python backend/test_whatsapp_direct.py <your_phone_number_with_country_code>")
    print("Example: python backend/test_whatsapp_direct.py 919876543210")
    print("\nTesting credentials with Meta Graph API phone number lookup...")
    # Validate token by checking phone number ID details
    headers = {"Authorization": f"Bearer {token}"}
    url = f"https://graph.facebook.com/v21.0/{phone_number_id}"
    try:
        res = httpx.get(url, headers=headers)
        print(f"Status Code: {res.status_code}")
        print(f"Response: {res.text}")
        if res.status_code == 200:
            print("\n✅ Meta WhatsApp API credentials are VALID and active!")
        else:
            print("\n❌ Meta WhatsApp API credential check failed.")
    except Exception as e:
        print(f"Error connecting to Meta API: {e}")
    sys.exit(0)

# Clean and format phone number
clean_phone = "".join(c for c in target_phone if c.isdigit())
if len(clean_phone) == 10:
    clean_phone = "91" + clean_phone

print(f"\n1. Sending plain-text WhatsApp message to: +{clean_phone}...")

url = f"https://graph.facebook.com/v21.0/{phone_number_id}/messages"
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

payload_text = {
    "messaging_product": "whatsapp",
    "to": clean_phone,
    "type": "text",
    "text": {
        "body": "🚛 *ISTN WhatsApp Test Message*\n\nHello! This is a test notification from India Shared Transport Network (ISTN).\nYour WhatsApp integration is working successfully! 🇮🇳"
    }
}

try:
    response = httpx.post(url, json=payload_text, headers=headers, timeout=15.0)
    print(f"Plain text status: {response.status_code}")
    print(f"Plain text response: {response.text}")
    if response.status_code in (200, 201):
        print("\n🎉 WhatsApp message successfully SENT!")
    else:
        print("\n2. Trying official 'hello_world' template (required if outside 24h customer window)...")
        payload_template = {
            "messaging_product": "whatsapp",
            "to": clean_phone,
            "type": "template",
            "template": {
                "name": "hello_world",
                "language": {"code": "en_US"}
            }
        }
        res_tpl = httpx.post(url, json=payload_template, headers=headers, timeout=15.0)
        print(f"Template status: {res_tpl.status_code}")
        print(f"Template response: {res_tpl.text}")
        if res_tpl.status_code in (200, 201):
            print("\n🎉 WhatsApp template message successfully SENT!")
except Exception as e:
    print(f"\n❌ Request failed: {e}")

