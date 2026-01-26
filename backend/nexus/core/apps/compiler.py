import aiohttp
from typing import Dict, List
from backend.app.models import Operative
from backend.nexus.core.apps.base import NexusApp

class CompilerApp(NexusApp):
    """
    GCC Sandbox Application.
    Allows operatives to write C code, compile it remoteley, and see the execution results.
    """
    
    def __init__(self):
        super().__init__("GCC Sandbox")
        # In a real expanded persistent app, we might load this from DB or a file.
        # For now, it's ephemeral session memory.
        self.code_buffer: List[str] = []

    def on_start(self, operative: Operative, session_state: Dict) -> Dict:
        self.code_buffer = [] # Reset buffer on start
        return {
            "lines": [
                "GCC SANDBOX ENVIRONMENT v1.0 [Alpine/Musl]",
                "------------------------------------------",
                "WARNING: Ephemeral Container. Code lost on exit.",
                "",
                "Interactive Mode:",
                "  - Type valid C code line-by-line.",
                "  - Type 'COMPILE' to build and execute.",
                "  - Type 'SHOW' to view current buffer.",
                "  - Type 'CLEAR' to reset buffer.",
                "  - Type 'EXIT' to close sandbox.",
                "",
                "#include <stdio.h> is recommended."
            ],
            "phase_update": "APP_START"
        }

    async def process_input(self, cmd: str, operative: Operative, session_state: Dict) -> Dict:
        clean_cmd = cmd.strip()
        cmd_upper = clean_cmd.upper()
        
        # 1. Control Commands
        if cmd_upper == "EXIT":
            return {
                "lines": ["Closing Compiler Connection..."],
                "phase_update": "APP_EXIT"
            }
            
        if cmd_upper == "CLEAR":
            self.code_buffer = []
            return {
                "lines": ["Buffer cleared."],
                "phase_update": None
            }
            
        if cmd_upper == "SHOW":
            if not self.code_buffer:
                return {"lines": ["Buffer is empty."], "phase_update": None}
            
            # Format with line numbers for readability
            display_lines = ["CURRENT BUFFER:"]
            for idx, line in enumerate(self.code_buffer):
                display_lines.append(f"{idx+1:02d} | {line}")
            display_lines.append("----------------")
            
            return {
                "lines": display_lines,
                "phase_update": None
            }
            
        if cmd_upper == "TEMPLATE":
            self.code_buffer = [
                "#include <stdio.h>",
                "",
                "int main() {",
                "    printf(\"CODE_HERE\\n\");",
                "    return 0;",
                "}"
            ]
            return {
                "lines": ["Template loaded. Type 'SHOW' to view."],
                "phase_update": None
            }

        if cmd_upper == "COMPILE":
            if not self.code_buffer:
                return {"lines": ["Error: Buffer empty. No code to compile."], "phase_update": None}
            
            # Prepare code
            full_code = "\n".join(self.code_buffer)
            
            return await self._send_to_compiler(full_code, session_state)

        # 2. Syntax Helper (Optional)
        # We could add simple checks here, but let's keep it raw.
        
        # 3. Add to Buffer
        self.code_buffer.append(cmd)
        
        return {
            "lines": [f"L{len(self.code_buffer)} OK"],
            "phase_update": None
        }

    async def _send_to_compiler(self, code: str, session_state: Dict) -> Dict:
        """
        Sends the code to the internal compiler service.
        """
        # Internal Docker DNS name 'compiler' port 5000
        url = "http://compiler:5000/run"
        
        try:
            async with aiohttp.ClientSession() as session:
                # We send providing explicit language, though server assumes C
                payload = {"code": code, "language": "c"}
                
                async with session.post(url, json=payload, timeout=10) as response:
                    if response.status != 200:
                        return {
                            "lines": [f"COMPILER ERROR: HTTP {response.status}"],
                            "phase_update": None
                        }
                    
                    data = await response.json()
                    
                    # Formatter Output
                    output_lines = [
                        "COMPILATION & EXECUTION REPORT",
                        "------------------------------"
                    ]
                    
                    if data.get("error"):
                        output_lines.append("STDERR / COMPILER ERRORS:")
                        output_lines.extend(data["error"].split('\n'))
                    
                    if data.get("output"):
                        output_lines.append("STDOUT:")
                        output_lines.extend(data["output"].split('\n'))
                        
                    exit_code = data.get("exit_code")
                    status = "SUCCESS" if exit_code == 0 else f"FAILED (Exit Code {exit_code})"
                    output_lines.append(f"\nSTATUS: {status}")
                    
                    # --- GAMEPLAY LOOP: MEMORY DUMP ---
                    # Only if compilation was successful and user is in Ep2
                    if exit_code == 0 and session_state.get("active_mission") == "ep2_cemetery":
                         output_lines.append("")
                         output_lines.append("[SYSTEM GLITCH DETECTED] Memory Dump Stream...")
                         output_lines.append("[0x7C00] LEAK: ACCESS_KEY_777")
                         output_lines.append("[0x7C10] ...SEGMENT END")

                    return {
                        "lines": output_lines,
                        "phase_update": None
                    }

        except Exception as e:
            return {
                "lines": [
                    "CONNECTION FAILURE: Could not reach Compiler Service.",
                    f"Debug Info: {str(e)}",
                    "Make sure the 'compiler' container is running."
                ],
                "phase_update": None
            }
    
    def on_exit(self, operative: Operative) -> Dict:
        self.code_buffer = []
        return {"lines": ["Sandbox session terminated."]}
