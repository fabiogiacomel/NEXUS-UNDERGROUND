import requests

print("Attempting to register 'fabio'...")
try:
    res = requests.post("http://localhost:8000/api/v1/auth/register", params={"nickname": "fabio", "mac_address": "DEBUG_DEVICE"})
    print(f"Status Code: {res.status_code}")
    print(f"Body: {res.text}")
except Exception as e:
    print(f"Connection Failed: {e}")
