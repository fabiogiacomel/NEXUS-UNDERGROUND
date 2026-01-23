import socketio
import time
import sys

# Initialize Socket.IO Client
sio = socketio.Client()

@sio.event
def connect():
    print("[+] Connected to backend")
    # Identify first
    print("[>] Sending Identity: phantom_tester")
    sio.emit('terminal_input', {"cmd": "phantom_tester"})

@sio.event
def terminal_output(data):
    print(f"[<] Received Output: {data}")
    msg = data.get("lines", [])
    msg_str = str(msg)
    
    # 1. Check for Login Success -> Send Hint
    if "Welcome" in msg_str:
        print("[+] Logged in. Sending hint...")
        sio.emit('terminal_input', {"cmd": "hint"})
        return

    # 2. Check for Hint Response (Success cases)
    if any("Phantom:" in line for line in msg):
        print("[SUCCESS] Hint received from Phantom.")
        sio.disconnect()
        sys.exit(0)
    
    if "[Protocolo de Emergência]" in msg_str or "[OFFLINE]" in msg_str:
         print(f"[SUCCESS] Offline fallback triggered: {msg_str}")
         sio.disconnect()
         sys.exit(0)

    # 3. Ignore intermediate messages
    if "Identity confirmed" in msg_str or "Type 'help'" in msg_str:
        return

    # 4. Failure
    print("[FAIL] Unexpected response.")
    # sio.disconnect()
    # sys.exit(1)

@sio.event
def disconnect():
    print("[-] Disconnected")

if __name__ == "__main__":
    try:
        sio.connect('http://localhost:8000', wait_timeout=10)
        sio.wait()
    except Exception as e:
        print(f"[ERROR] {e}")
        sys.exit(1)
