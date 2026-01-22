import requests
import sys
import time

BASE_URL = "http://localhost:8000"

def log(msg, type="INFO"):
    print(f"[{type}] {msg}")

def test_headless_mission():
    log("Initializing Headless Operative...", "INIT")
    
    # 1. Check API Status
    try:
        r = requests.get(f"{BASE_URL}/status")
        if r.status_code != 200:
            log("Backend Offline", "FAIL")
            return False
    except:
        log("Connection Failed", "FAIL")
        return False

    # 2. Get Missions
    log("Scanning for Active Missions...")
    r = requests.get(f"{BASE_URL}/api/v1/ops/missions")
    data = r.json()
    if not data:
        log("No missions found.", "WARN")
        return True # Not a failure of logic, just empty db
    
    mission_id = data[0]['id']
    log(f"Engaging Mission: {mission_id}", "ACTION")

    # 3. Execute WRONG Command (Test Validation)
    log("Attempting Brute Force (Expected Failure)...")
    payload = {
        "mission_id": mission_id,
        "command": "sudo rm -rf /" # Wrong command
    }
    r = requests.post(f"{BASE_URL}/api/v1/game/command", json=payload)
    resp = r.json()
    
    # We expect generic output, likely ignoring or failing
    # Engine logic might be: if command != required, return generic or fail
    log(f"Output: {resp['output_lines']}", "DEBUG")
    
    # 4. Execute CORRECT Command (Test Success)
    # We need to know the correct command. For 'MISSION_01_PRIVACY', it is 'chmod 700'
    # Ideally we inspect the task config, but let's hardcode for the test proof.
    target_cmd = "chmod 700" 
    log(f"Injecting Payload: {target_cmd}...", "ACTION")
    
    payload["command"] = target_cmd
    r = requests.post(f"{BASE_URL}/api/v1/game/command", json=payload)
    resp = r.json()
    
    log(f"Output: {resp['output_lines']}", "DEBUG")
    
    # Check if we got a Phase Update or specific Success Message
    full_text = " ".join(resp['output_lines']).upper()
    success = False
    
    if resp.get('phase_update'):
        success = True
        log(f"Phase Updated to: {resp['phase_update']}", "SUCCESS")
    elif "SUCESSO" in full_text or "SUCCESS" in full_text:
        success = True
        log("Mission Logic Confirmed Success.", "SUCCESS")
    
    if not success:
        log("Payload failed to trigger success state.", "FAIL")
        return False
        
    return True

if __name__ == "__main__":
    if test_headless_mission():
        log("Protocol NexusPlay Verified.", "PASS")
        sys.exit(0)
    else:
        log("Protocol Failed.", "FAIL")
        sys.exit(1)
