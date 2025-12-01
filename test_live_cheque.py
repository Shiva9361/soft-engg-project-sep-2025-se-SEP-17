import httpx
import base64
import sys
import os
import json

# Configuration
BASE_URL = "http://localhost:8000"
# Using credentials found in scripts/test_cheque.sh
EMAIL = "testuser@bank.com"
PASSWORD = "TestPassword@123!"
IMAGE_PATH = "cheque.jpg"

def login():
    print(f"Logging in as {EMAIL}...")
    try:
        response = httpx.post(
            f"{BASE_URL}/auth/login",
            json={"email": EMAIL, "password": PASSWORD},
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        token = response.json().get("access_token")
        print("Login successful.")
        return token
    except httpx.HTTPStatusError as e:
        print(f"Login failed: {e.response.text}")
        sys.exit(1)
    except Exception as e:
        print(f"Connection error: {e}")
        sys.exit(1)

def validate_cheque(token):
    if not os.path.exists(IMAGE_PATH):
        print(f"Error: {IMAGE_PATH} not found.")
        sys.exit(1)

    with open(IMAGE_PATH, "rb") as f:
        image_data = f.read()
        base64_image = base64.b64encode(image_data).decode("utf-8")

    payload = {
        "cheque_image_base64": base64_image,
        "account_number": "1234567890", # Dummy, service seems to ignore for now
        "amount": 5000.00 # Dummy, matching the image
    }

    print(f"Sending cheque validation request to {BASE_URL}/cheque/validate...")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    try:
        response = httpx.post(
            f"{BASE_URL}/cheque/validate",
            json=payload,
            headers=headers,
            timeout=60.0 # Increased timeout for Groq
        )
        print(f"Status Code: {response.status_code}")
        print("Response:")
        print(json.dumps(response.json(), indent=2))
    except httpx.HTTPStatusError as e:
        print(f"Request failed: {e.response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    token = login()
    validate_cheque(token)
