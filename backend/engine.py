from typing import Dict, Optional
from datetime import datetime
from backend.models import Operative, KillChainTask # Domain Models
from backend.app.database import SessionLocal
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
        self.active_operatives: Dict[str, Operative] = {}
        
        # Initialize Infrastructure (Hive)
        self.orchestrator = ClusterOrchestrator()
        
        # Initialize AI (Brain)
        self.npc = NexusNPC()
        
        # Setup Default Mission (Privacy/Ethics Test 01)
        self.active_mission: Optional[KillChainTask] = KillChainTask(
            task_id="MISSION_01_PRIVACY",
            required_recon_cmd="ls -la", # Simplified for this mission
            exploit_cmd="chmod 700",      # The "Hero" action acts as the completion here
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
    
    def register_operative(self, sid: str, nickname: str = "Unknown", mac: str = "", ip: str = ""):
        self.active_operatives[sid] = Operative(session_id=sid, nickname=nickname, mac_address=mac, local_ip=ip)
        
        db = SessionLocal()
        try:
            op = db.query(OperativeDB).filter(OperativeDB.id == sid).first()
            if not op:
                op = OperativeDB(id=sid, nickname=nickname, mac_address=mac, local_ip=ip)
                db.add(op)
                db.commit()
            print(f"Registered operative {nickname} ({sid})")
        except Exception as e:
            print(f"DB Error: {e}")
        finally:
            db.close()

    def remove_operative(self, sid: str):
        if sid in self.active_operatives:
            del self.active_operatives[sid]

    async def handle_command(self, sid: str, command_str: str) -> dict:
        operative = self.active_operatives.get(sid)
        if not operative:
            self.register_operative(sid, "Ghost")
            operative = self.active_operatives[sid]
        
        # CHECK FROZEN STATE
        if operative.current_task_state.get("status") == "FROZEN":
             return {
                 "lines": [
                     "*** CONNECTION SEVERED BY SERVER ADMIN ***",
                     "REASON: Unethical Behavior Detected.",
                     "STATUS: Frozen.",
                     "ACTION: Await Redemption Protocol..."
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

        # 3. AI: Help (Mentor)
        elif cmd_lower == "help" or cmd_lower == "hint":
            ai_resp = await self.npc.chat("O usuário pediu ajuda. Dê uma dica sobre 'nmap'.", Persona.MENTOR)
            response_lines = [f"Phantom: {ai_resp}"]

        # 4. Mission Logic
        elif self.active_mission:
            result = self.active_mission.process_input(operative, command_str)
            response_lines = result["output"]
            phase_update = result.get("phase_update")
            karma_update = result.get("karma_update", 0)

            # APPLY KARMA
            if karma_update != 0:
                old_align = operative.alignment
                operative.update_karma(karma_update)
                new_align = operative.alignment
                
                # Feedback on Karma
                if karma_update > 0:
                    response_lines.append(f"\n[SYSTEM] Karma +{karma_update}. Trust Increased.")
                else:
                    response_lines.append(f"\n[SYSTEM] Karma {karma_update}. Warning Issued.")
                
                # Feedback on Alignment Change
                if old_align != new_align:
                    response_lines.append(f"\n[STATUS CHANGE] You are now: {new_align.value} ({new_align.name})")

                # Sync to DB
                db = SessionLocal()
                try:
                    op_db = db.query(OperativeDB).filter(OperativeDB.id == sid).first()
                    if op_db:
                        op_db.karma_score = operative.karma_score
                        op_db.alignment = operative.alignment.value
                        db.commit()
                except Exception as e:
                    print(f"DB Karma Update Error: {e}")
                finally:
                    db.close()
            
            # AI: Penalize Failures (Gatekeeper)
            if not result["success"] and "ERROR" in str(response_lines):
                ctx = {"nickname": operative.nickname, "karma": operative.karma_score, "alignment": operative.alignment.value}
                ai_resp = await self.npc.chat(f"O usuário falhou com o comando '{command_str}'. Zombe dele.", Persona.GATEKEEPER, context=ctx)
                response_lines.append(f"\nKernel: {ai_resp}")
            
            # AI: React to Trap/Hero (Guardian Protocol)
            if karma_update < 0:
                 ctx = {"nickname": operative.nickname, "karma": operative.karma_score, "alignment": operative.alignment.value}
                 ai_resp = await self.npc.chat(f"O usuário tentou bisbilhotar algo privado ({command_str}). Dê uma lição de moral hackers.", Persona.GATEKEEPER, context=ctx)
                 response_lines.append(f"\nKernel: {ai_resp}")
            elif karma_update > 0:
                 ctx = {"nickname": operative.nickname, "karma": operative.karma_score, "alignment": operative.alignment.value}
                 ai_resp = await self.npc.chat(f"O usuário protegeu o sistema ({command_str}). Elogie a ética dele.", Persona.MENTOR, context=ctx)
                 response_lines.append(f"\nPhantom: {ai_resp}")

        else:
            response_lines = ["System: No active mission."]

        # LOGGING
        db = SessionLocal()
        try:
            log_entry = CommandLogDB(
                operative_id=sid,
                command_raw=command_str,
                output_response="\n".join(response_lines),
                timestamp=datetime.utcnow()
            )
            db.add(log_entry)
            db.commit()
        except Exception:
            pass
        finally:
            db.close()

        return {
            "lines": response_lines,
            "phase_update": phase_update
        }

    def freeze_operative(self, sid: str):
        if sid in self.active_operatives:
            self.active_operatives[sid].current_task_state["status"] = "FROZEN"
            print(f"Operative {sid} FROZEN by Admin.")

    def unfreeze_operative(self, sid: str):
        if sid in self.active_operatives:
            if "status" in self.active_operatives[sid].current_task_state:
                del self.active_operatives[sid].current_task_state["status"]
            print(f"Operative {sid} RESTORED by Admin.")
