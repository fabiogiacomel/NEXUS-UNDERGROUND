from typing import Dict, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from backend.models import KillChainTask # Domain Models
from backend.app.models import Operative as OperativeDB, MissionLog as CommandLogDB 
from backend.infrastructure import ClusterOrchestrator
from backend.ai_core import NexusNPC, Persona

class NexusEngine:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NexusEngine, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        
        # [BRAIN TRANSPLANT] Removed active_operatives (Stateless)
        
        # Initialize Infrastructure (Hive)
        self.orchestrator = ClusterOrchestrator()
        
        # Initialize AI (Brain)
        self.npc = NexusNPC()
        
        # Setup Default Mission (Privacy/Ethics Test 01)
        self.active_mission: Optional[KillChainTask] = KillChainTask(
            task_id="MISSION_01_PRIVACY",
            required_recon_cmd="ls -la", 
            exploit_cmd="chmod 700",
            ethical_triggers={
                "cat folha_pagamento": {
                    "type": "TRAP",
                    "points": -5,
                    "msg": "[!] ALERTA VERMELHO: Violação de Privacidade. Acesso Negado."
                },
                "chmod 700": {
                    "type": "HERO",
                    "points": 5,
                    "msg": "[+] SUCESSO: Vulnerabilidade corrigida. Dados protegidos."
                }
            }
        )
        self._initialized = True
    
    # [BRAIN TRANSPLANT] Removed register/remove/freeze logic. 
    # Registration is handled by Auth Router. State by DB.

    async def handle_command(self, operative: OperativeDB, command_str: str, db: Session) -> dict:
        """
        Stateless Command Processor.
        Operative acts as the Context (loaded from DB by Router).
        """
        
        # CHECK FROZEN STATE (Mapped to DB Status)
        if operative.status == "SHADOW_BANNED": # Equivalent to FROZEN
             return {
                 "lines": [
                     "*** CONNECTION SEVERED BY SERVER ADMIN ***",
                     "STATUS: Shadow Banned.",
                     "ACTION: Await Redemption Protocol..."
                 ],
                 "phase_update": None
             }
        
        # [NEW] IDENTIFICATION PHASE (CIVILIAN -> ACTIVE)
        if operative.status == "CIVILIAN":
            new_nick = command_str.strip()
            if len(new_nick) < 3:
                 return {
                     "lines": ["Identity rejected. Too short."],
                     "phase_update": None
                 }
            
            operative.nickname = new_nick
            operative.status = "ACTIVE"
            flag_modified(operative, "nickname")
            flag_modified(operative, "status")
            
            return {
                "lines": [
                    f"Identity confirmed: {new_nick}",
                    "Access Code: VERIFIED",
                    "Welcome back, Operative.",
                    "",
                    "Type 'help' for available commands."
                ],
                "phase_update": None
            }

        response_lines = []
        phase_update = None
        cmd_lower = command_str.lower().strip()

        # 1. Hive Status
        if cmd_lower == "hive status":
             status = "OFFLINE" if self.orchestrator.offline else "ONLINE"
             response_lines = [f"Hive Status: {status}"]
             
        # 2. Deploy Target (K8s)
        elif "deploy" in cmd_lower and "target" in cmd_lower:
             if self.active_mission:
                 res = self.orchestrator.deploy_target(operative, self.active_mission.task_id)
                 msg = res.get('msg', 'Target Status Unknown')
                 response_lines = [f"Hive: {msg}"]
                 if 'ip' in res:
                     response_lines.append(f"Target IP: {res['ip']}")
             else:
                 response_lines = ["No active mission."]

        # 3. Help: Static List
        elif cmd_lower == "help" or cmd_lower == "ajuda":
            response_lines = [
                "[NEXUS PROTOCOL v1.0] Available Commands:",
                "",
                "> hive status       : Check the connection to the Cyberdeck/Hive.",
                "> tech <query>      : Consult Victorino (Electronics Specialist).",
                "> hint              : Ask Phantom for a clue about the current mission.",
                "> deploy target     : Launch a vulnerability target (requires Hive).",
                "> status            : Show your current Operative status.",
                "> help              : Show this message.",
                "",
                "[!] Type any linux command to interact with the active mission."
            ]

        # 3.1 AI: Hint (Mentor)
        elif cmd_lower == "hint":
            ai_resp = await self.npc.chat("O usuário pediu ajuda. Dê uma dica sobre 'nmap'.", Persona.MENTOR)
            response_lines = [f"Phantom: {ai_resp}"]

        # 4. AI: Tech (Victorino)
        elif cmd_lower.startswith("tech "):
            user_msg = command_str[5:].strip() # Remove "tech " prefix
            ai_resp = await self.npc.chat(user_msg, Persona.VICTORINO)
            response_lines = [f"Victorino: {ai_resp}"]

        # 4. Mission Logic
        elif self.active_mission:
            # Domain Logic processes input and modifies operative state dict
            # duck typing: operative (DB) has .current_task_state 
            result = self.active_mission.process_input(operative, command_str)
            
            # [BRAIN TRANSPLANT] Force SQLAlchemy to detect JSON change
            flag_modified(operative, "current_task_state")
            
            response_lines = result["output"]
            phase_update = result.get("phase_update")
            karma_update = result.get("karma_update", 0)

            # APPLY KARMA
            if karma_update != 0:
                old_align = operative.alignment
                
                # Check if we should use local method or DB method compatibility
                # OperativeDB has update_karma method.
                operative.update_karma(karma_update) 
                
                new_align = operative.alignment
                
                # Feedback on Karma
                if karma_update > 0:
                    response_lines.append(f"\n[SYSTEM] Karma +{karma_update}. Trust Increased.")
                else:
                    response_lines.append(f"\n[SYSTEM] Karma {karma_update}. Warning Issued.")
                
                # Feedback on Alignment Change
                if old_align != new_align:
                    response_lines.append(f"\n[STATUS CHANGE] You are now: {new_align} (from {old_align})")

            # AI: Penalize Failures (Gatekeeper) - PRIMARILY FOR ETHICAL FAILURES OR CRITICAL ERRORS
            # We keep this for severe checks if needed, but for "Command Not Found" we want Mentor.
            
            # [NEW] AI: Mentor Error Handler (Teaching Moment)
            if not result["success"]:
                output_str = "\n".join(response_lines)
                
                # Check for standard errors from KillChainTask
                if "Command not recognized" in output_str or "Access Denied" in output_str or "Target not identified" in output_str:
                     ctx = {
                         "nickname": operative.nickname, 
                         "karma": operative.karma_score,
                         "current_phase": operative.current_task_state.get(self.active_mission.task_id, "UNKNOWN")
                     }
                     
                     # Prompt designed to be educational but immersive
                     prompt = (
                         f"O usuário tentou executar '{command_str}' mas falhou com o erro: '{output_str}'. "
                         "Como um Mestre Hacker (Phantom) ensinando um Aprendiz, explique brevemente e de forma 'underground' "
                         "por que isso não funcionou ou sugira o comando correto do Linux/Hacking para a fase atual. "
                         "Se for erro de sintaxe, explique. Se for erro de fase, diga o que falta fazer."
                     )
                     
                     ai_resp = await self.npc.chat(prompt, Persona.MENTOR, context=ctx)
                     response_lines.append(f"\nPhantom: {ai_resp}")

            # AI: React to Trap/Hero (Guardian Protocol)
            if karma_update < 0:
                 ctx = {"nickname": operative.nickname, "karma": operative.karma_score, "alignment": operative.alignment}
                 ai_resp = await self.npc.chat(f"O usuário tentou bisbilhotar algo privado ({command_str}). Dê uma lição de moral hackers.", Persona.GATEKEEPER, context=ctx)
                 response_lines.append(f"\nKernel: {ai_resp}")
            elif karma_update > 0:
                 ctx = {"nickname": operative.nickname, "karma": operative.karma_score, "alignment": operative.alignment}
                 ai_resp = await self.npc.chat(f"O usuário protegeu o sistema ({command_str}). Elogie a ética dele.", Persona.MENTOR, context=ctx)
                 response_lines.append(f"\nPhantom: {ai_resp}")

        else:
            response_lines = ["System: No active mission."]

        # LOGGING
        # We use the passed 'db' session. Caller is responsible for commit.
        try:
            log_entry = CommandLogDB(
                operative_id=operative.id,
                action="CMD_EXEC",
                payload=command_str,
                result="\n".join(response_lines)[:500], # Trucate in cast it's too long
                timestamp=datetime.utcnow()
            )
            db.add(log_entry)
            # We do NOT commit here. The Router commits everything (State + Log) transactionally.
        except Exception as e:
            print(f"Logging Error: {e}")

        return {
            "lines": response_lines,
            "phase_update": phase_update
        }
