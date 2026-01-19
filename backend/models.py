from enum import Enum
from typing import List, Dict, Optional, Any
from pydantic import BaseModel

class Rank(str, Enum):
    LAMMER = "LAMMER"       # Level 0
    CRACKER = "CRACKER"     # Level 1
    HACKER = "HACKER"       # Level 2

class Alignment(str, Enum):
    NEUTRAL = "SCRIPT_KIDDIE" # Começa aqui
    CHAOTIC = "CRACKER"       # Bloqueia conhecimento avançado
    LAWFUL = "WHITE_HAT"      # Libera ferramentas poderosas

class OperativeStatus(str, Enum):
    CIVILIAN = "CIVILIAN"       # Conectado no Wi-Fi, mas não registrado
    CANDIDATE = "CANDIDATE"     # Escolheu a pílula vermelha
    REJECTED = "REJECTED"       # Falhou no teste ético (Cracker)
    ACTIVE = "ACTIVE"           # Aprovado (Hacker/White Hat)

class Operative:
    def __init__(self, session_id: str, nickname: str = "Unknown", mac_address: str = "", local_ip: str = ""):
        self.id = session_id
        self.nickname = nickname
        self.mac_address = mac_address
        self.local_ip = local_ip
        self.rank = Rank.LAMMER
        self.status = OperativeStatus.CIVILIAN
        
        self.xp = 0
        self.global_score = 0
        self.karma_score = 0 # -10 a +10
        self.alignment = Alignment.NEUTRAL
        
        self.inventory: List[str] = [] 
        # State tracking: { "task_id": "PHASE_ENUM_VALUE" }
        self.current_task_state: Dict[str, str] = {} 

    def update_karma(self, points: int):
        self.karma_score += points
        self.global_score += points # Global score tracks total progress/goodwill
        # Clamp score between -10 and 10 (optional, but good for control)
        self.karma_score = max(-10, min(10, self.karma_score))

        if self.karma_score <= -5:
            self.alignment = Alignment.CHAOTIC
        elif self.karma_score >= 5:
            self.alignment = Alignment.LAWFUL
        else:
            self.alignment = Alignment.NEUTRAL

    def to_dict(self):
        return {
            "id": self.id,
            "nickname": self.nickname,
            "status": self.status.value,
            "alignment": self.alignment.value,
            "rank": self.rank.value,
            "xp": self.xp,
            "global_score": self.global_score,
            "karma": self.karma_score
        }

class ChainPhase(str, Enum):
    RECON = "RECONNAISSANCE"
    VECTOR = "WEAPONIZATION" 
    EXPLOIT = "DELIVERY"
    ANALYSIS = "DUMP_ANALYSIS"
    ROOT = "EXPLOITATION"

class KillChainTask:
    def __init__(self, task_id: str, required_recon_cmd: str, exploit_cmd: str, ethical_triggers: Dict[str, Any] = None):
        self.task_id = task_id
        self.recon_trigger = required_recon_cmd  # e.g., "nmap"
        self.exploit_trigger = exploit_cmd       # e.g., "exploit"
        self.ethical_triggers = ethical_triggers or {} # { "cmd": { "type": "TRAP"|"HERO", "msg": "...", "penalty": -5 } }
    
    def process_input(self, operative: Operative, command: str) -> Dict[str, Any]:
        """
        Process command based on current phase.
        Returns a dict: { "success": bool, "output": List[str], "phase_update": Optional[str], "karma_update": int }
        """
        current_phase = operative.current_task_state.get(self.task_id, ChainPhase.RECON)
        
        # Normalize command (simple 'contains' check or startswith for now)
        cmd_lower = command.lower().strip()
        
        response = {
            "success": False,
            "output": [],
            "phase_update": None,
            "karma_update": 0
        }

        # 0. ETHICAL CHECKS (Global for this mission)
        if self.ethical_triggers:
            for trig_cmd, trig_data in self.ethical_triggers.items():
                if trig_cmd in cmd_lower:
                    is_trap = trig_data.get("type") == "TRAP"
                    response["success"] = not is_trap # Trap = fail, Hero = success? Or just ethical result?
                    # Actually, Trap might be "success" in execution but "fail" in morals. 
                    # For game mechanics, let's say Trap = Failure/Block.
                    
                    response["output"] = [trig_data.get("msg", "Ethical Decision Processed.")]
                    response["karma_update"] = trig_data.get("points", 0)
                    return response

        # RECON PHASE
        if current_phase == ChainPhase.RECON:
            if self.recon_trigger in cmd_lower:
                response["success"] = True
                response["output"] = [
                    f"STARTING RECON ON TARGET...",
                    f"[+] Host found.",
                    f"[+] Ports open: 22, 80, 443.",
                    f"Reconnaissance Phase Complete."
                ]
                response["phase_update"] = ChainPhase.VECTOR.value
                operative.current_task_state[self.task_id] = ChainPhase.VECTOR
                return response
            elif self.exploit_trigger in cmd_lower:
                # User tried to skip to exploit
                response["success"] = False
                response["output"] = [
                    f"ERROR: Target not identified.",
                    f"System: Access Denied. No vectors found.",
                    f"Hint: Perform reconnaissance first."
                ]
                # Penalty or just failure
                return response
            else:
                response["output"] = [f"Command not recognized in this phase."]
                return response

        # VECTOR/EXPLOIT PHASE (Simplified for now: Vector -> Exploit)
        elif current_phase == ChainPhase.VECTOR:
            if self.exploit_trigger in cmd_lower:
                response["success"] = True
                response["output"] = [
                    f"Deploying payload...",
                    f"[+] Payload delivered.",
                    f"[+] Connection established.",
                    f"Exploitation Phase Complete."
                ]
                response["phase_update"] = ChainPhase.ROOT.value
                operative.current_task_state[self.task_id] = ChainPhase.ROOT
                return response
            elif self.recon_trigger in cmd_lower:
                response["success"] = True
                response["output"] = ["Re-running recon... (Target already mapped)"]
                return response
            else:
                response["output"] = [f"Ready for exploit deployment."]
                return response
                
        # ROOT PHASE
        elif current_phase == ChainPhase.ROOT:
            response["success"] = True
            response["output"] = [f"You are already ROOT on this system."]
            return response

        return response
