import requests
import json

url = "http://localhost:8000/api/v1/conductor/units"
payload = {"callsign": "API_TEST_UNIT", "access_code": "999"}
headers = {'Content-Type': 'application/json'}

try:
    print(f"POST {url}")
    response = requests.post(url, json=payload, headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
