from backend.engine import NexusEngine
from backend.app.models import Operative
from unittest.mock import MagicMock
import asyncio
import sys

def debug_help():
    print("--- DEBUGGING HELP COMMAND ---")
    
    # Mock DB
    db = MagicMock()

    # Mock Operative (Simulate User State)
    op = Operative(
        id="mock_id",
        nickname="fabio", 
        status="ACTIVE", 
        group_name="PLATEIA",
        current_task_state=None
    )

    # Init Engine
    try:
        engine = NexusEngine()
    except Exception as e:
        print(f"[ERROR] Engine Init Failed: {e}")
        return

    # Test Cases
    commands = ["help", " help ", "HELP", "pwd"]
    
    for cmd in commands:
        print(f"\n[*] Testing command: '{cmd}'")
        try:
            res = asyncio.run(engine.handle_command(op, cmd, db))
            lines = res.get("lines", [])
            print(f"    Output Lines: {len(lines)}")
            if lines:
                print(f"    First Line: {lines[0]}")
            
            if "Available Commands" in str(lines):
                print("    [PASS] Help Menu Triggered")
            elif "current_dir" in str(lines):
                print("    [PASS] PWD Triggered")
            else:
                print(f"    [FAIL] Response: {lines}")
                
        except Exception as e:
            print(f"    [ERROR] Execution Failed: {e}")

if __name__ == "__main__":
    debug_help()
