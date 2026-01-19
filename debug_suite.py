import requests
import sys
import time
import uuid

BASE_URL = "http://localhost:8000"

def log(scenario, msg, status="INFO"):
    print(f"[{scenario}] [{status}] {msg}")

def test_pulse_check():
    SCENARIO = "A-PULSE"
    log(SCENARIO, "Checking System Pulse...")
    try:
        r = requests.get(f"{BASE_URL}/status", timeout=5)
        if r.status_code == 200:
            log(SCENARIO, f"System Online. Response: {r.json()}", "PASS")
            return True
        else:
            log(SCENARIO, f"Status Code: {r.status_code}", "FAIL")
            return False
    except requests.exceptions.ConnectionError:
        log(SCENARIO, "Connection Refused. Backend is likely DOWN.", "CRITICAL")
        return False
    except Exception as e:
        log(SCENARIO, f"Unexpected Error: {e}", "FAIL")
        return False

def test_auth_identity():
    SCENARIO = "B-IDENTITY"
    log(SCENARIO, "Checking Database & Auth...")
    
    # Mock Operative
    mock_id = f"debug_{str(uuid.uuid4())[:8]}"
    
    try:
        # Register (Idempotent-ish for debug)
        params = {"nickname": f"DebugBot_{mock_id}", "mac_address": mock_id}
        r = requests.post(f"{BASE_URL}/api/v1/auth/register", params=params)
        
        if r.status_code == 200:
            data = r.json()
            log(SCENARIO, f"Registered Operative: {data.get('operative_id')}", "PASS")
            return True, data.get('operative_id')
        else:
            log(SCENARIO, f"Registration Failed: {r.text}", "FAIL")
            return False, None
    except Exception as e:
        log(SCENARIO, f"Auth Error: {e}", "FAIL")
        return False, None

def test_headless_gamer(op_id):
    SCENARIO = "C-GAMER"
    log(SCENARIO, "Checking NexusPlay Game Logic...")
    
    if not op_id:
        log(SCENARIO, "Skipping (No Operative ID)", "SKIP")
        return False

    # 1. Get Mission
    try:
        r = requests.get(f"{BASE_URL}/api/v1/ops/missions")
        missions = r.json()
        if not missions:
            log(SCENARIO, "No Missions Found in DB.", "WARN")
            return True # Not a crash
        
        mission_id = missions[0]['id']
        log(SCENARIO, f"Targeting Mission: {mission_id}")
        
        # 2. Execute Valid Command (Wait, we rely on game_router to use a simplified sid)
        # In `game_router.py`, we hardcoded `sid = "REST_API_USER"`.
        # So we don't strictly need the auth token, but let's test the endpoint connectivity.
        
        payload = {
            "mission_id": mission_id,
            "command": "ls -la" # Generic Recon
        }
        
        r = requests.post(f"{BASE_URL}/api/v1/game/command", json=payload)
        if r.status_code == 200:
            resp = r.json()
            log(SCENARIO, f"Command Executed. Success: {resp.get('success')}. Lines: {len(resp.get('output_lines', []))}", "PASS")
            return True
        else:
            log(SCENARIO, f"Game API Failed: {r.text}", "FAIL")
            return False

    except Exception as e:
        log(SCENARIO, f"Game Logic Error: {e}", "FAIL")
        return False

def test_ghost_dj(op_id):
    SCENARIO = "D-MEDIA"
    log(SCENARIO, "Checking Media & Chat...")
    
    # 1. Media Tracks
    try:
        r = requests.get(f"{BASE_URL}/api/tracks/")
        if r.status_code == 200:
            tracks = r.json()
            log(SCENARIO, f"Media Valid. Tracks found: {len(tracks)}", "PASS")
        else:
            log(SCENARIO, f"Media API Failed: {r.status_code}", "FAIL")
            return False
    except Exception as e:
        log(SCENARIO, f"Media Error: {e}", "FAIL")
        return False

    # 2. Chat (Oracle)
    try:
        # Chat might fail if LLM (Ollama) is down, but backend should handle it gracefully
        payload = {
            "mission_id": "op_intro",
            "message": "System Status Check"
        }
        r = requests.post(f"{BASE_URL}/api/v1/chat/interact", json=payload)
        if r.status_code == 200:
            ans = r.json().get('message', '')
            log(SCENARIO, f"Oracle Responded: {ans[:50]}...", "PASS")
            return True
        else:
            log(SCENARIO, f"Chat API Failed: {r.text}", "FAIL")
            return False
    except Exception as e:
         log(SCENARIO, f"Chat Error: {e}", "FAIL")
         return False

def run_suite():
    print("=== NEXUS EMERGENCY DEBUG SUITE ===")
    
    # Layer 0 Check: Is Python Syntax Valid? (Implicit by running this script, assuming imports are standard)
    
    # Layer 1: Pulse
    pulse_ok = test_pulse_check()
    if not pulse_ok:
        print("\n!!! CRITICAL FAILURE: SYSTEM IS DOWN !!!")
        sys.exit(1)
        
    # Layer 2: Auth
    auth_ok, op_id = test_auth_identity()
    
    # Layer 3: Game
    game_ok = test_headless_gamer(op_id)
    
    # Layer 4: Media
    media_ok = test_ghost_dj(op_id)
    
    print("\n=== SUMMARY ===")
    print(f"PULSE: {'[OK]' if pulse_ok else '[FAIL]'}")
    print(f"AUTH:  {'[OK]' if auth_ok else '[FAIL]'}")
    print(f"GAME:  {'[OK]' if game_ok else '[FAIL]'}")
    print(f"MEDIA: {'[OK]' if media_ok else '[FAIL]'}")
    
    if pulse_ok and auth_ok and game_ok and media_ok:
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    run_suite()
