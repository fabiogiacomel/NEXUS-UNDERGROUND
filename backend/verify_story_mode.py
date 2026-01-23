import socketio
import time
import sys

# Initialize Socket.IO Client
sio = socketio.Client()
PROMPT = "Escreva o Prólogo do DEV.2026 PORTAS"

@sio.event
def connect():
    print("[+] Connected to backend")
    print("[>] Identifying as storyteller...")
    sio.emit('terminal_input', {"cmd": "phantom_storyteller"})

@sio.event
def terminal_output(data):
    print(f"[<] Received Output: {data}")
    msg = data.get("lines", [])
    msg_str = str(msg)
    
    # 1. Login Success -> Send Story Prompt
    if "Welcome" in msg_str:
        print(f"[+] Logged in. Sending Prompt: '{PROMPT}'")
        sio.emit('terminal_input', {"cmd": PROMPT})
        return

    # 2. Check for AI Success (Phantom Response)
    if "Phantom:" in msg_str:
        print("[SUCCESS] AI Responded!")
        print(f"Response Length: {len(msg_str)}")
        if "Emergência" in msg_str or "Protocolo" in msg_str:
             print("[FAIL] Received Offline Fallback.")
             sio.disconnect()
             sys.exit(1)
        else:
             print("[PASS] Creative response received.")
             sio.disconnect()
             sys.exit(0)

    # 3. Check for Recognition Error
    if "Command not recognized" in msg_str:
        print("[FAIL] Command was not routed to AI.")
        sio.disconnect()
        sys.exit(1)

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
