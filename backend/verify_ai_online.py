import socketio
import time
import sys

# Initialize Socket.IO Client
sio = socketio.Client()

@sio.event
def connect():
    print("[+] Connected to backend")
    # Identify
    print("[>] Sending Identity: phantom_story_tester")
    sio.emit('terminal_input', {"cmd": "phantom_story_tester"})

@sio.event
def terminal_output(data):
    print(f"[<] Received Output: {data}")
    msg = data.get("lines", [])
    msg_str = str(msg)
    
    # 1. Login Success -> Send Tech Command (Victorino or Phantom/Hint)
    if "Welcome" in msg_str:
        print("[+] Logged in. Sending Story Request...")
        # Using 'hint' goes to Mentor persona.
        # But 'hint' usually doesn't take arguments in current implementation?
        # Wait, 'hint' implementation in engine.py:
        # elif cmd_lower == "hint": ... ai_resp = await self.npc.chat("O usuário pediu ajuda...", ...)
        # It ignores user args for 'hint'.
        
        # WE NEED TO TEST 'tech <query>' to get custom input through, OR fix 'hint' to accept args if that was the intent.
        # The user said "Escreva o Prólogo...". This sounds like a CHAT command.
        # For now, let's use 'tech Escreva o Prólogo...' which goes to Victorino, OR just 'hint' to ensure it works at all.
        
        # Actually, let's test 'hint' first to ensure it's ONLINE.
        sio.emit('terminal_input', {"cmd": "hint"})
        return

    # 2. Check for AI Success
    if "[Protocolo de Emergência]" in msg_str or "[OFFLINE]" in msg_str:
         print(f"[FAIL] Still Offline: {msg_str}")
         sio.disconnect()
         sys.exit(1)

    if "Phantom:" in msg_str:
        print("[SUCCESS] Online Response Received!")
        print(msg_str)
        sio.disconnect()
        sys.exit(0)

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
