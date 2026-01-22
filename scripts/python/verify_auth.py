
import requests
import uuid
import sys

API_URL = "http://localhost:8000/api/v1"

def test_auth_flow():
    print(f"[*] Testing Auth Flow against {API_URL}")
    
    # Generate random identity
    mac = str(uuid.uuid4())
    nickname = f"Speaker_{mac[:4]}"
    
    # 1. Register
    print(f"\n[1] Registering {nickname} ({mac})...")
    try:
        reg_payload = {"nickname": nickname, "mac_address": mac}
        # Note: /register expects query params in the current router implementation?
        # Let's check auth_router.py again. 
        # @router.post("/register") async def register(request: Request, nickname: str, mac_address: str, ...)
        # It takes them as query parameters primarily if not defined as Body model.
        
        # Requests handles params for query string
        resp = requests.post(f"{API_URL}/auth/register", params=reg_payload)
        
        if resp.status_code == 200:
            data = resp.json()
            print(f"[+] REGISTER SUCCESS: {data}")
            operative_id = data.get("operative_id")
        else:
            print(f"[-] REGISTER FAILED: {resp.status_code} - {resp.text}")
            sys.exit(1)
            
    except Exception as e:
        print(f"[-] EXCEPTION: {e}")
        sys.exit(1)

    # 2. Restore (Login)
    print(f"\n[2] Restoring Session for {operative_id}...")
    try:
        restore_payload = {"operative_id": operative_id, "nickname": nickname}
        resp = requests.post(f"{API_URL}/auth/restore", json=restore_payload)
        
        if resp.status_code == 200:
            data = resp.json()
            print(f"[+] RESTORE SUCCESS: {data}")
        else:
            print(f"[-] RESTORE FAILED: {resp.status_code} - {resp.text}")
            sys.exit(1)
            
    except Exception as e:
        print(f"[-] EXCEPTION: {e}")
        sys.exit(1)
        
    print("\n[+] AUTH FLOW VERIFIED.")

if __name__ == "__main__":
    test_auth_flow()
