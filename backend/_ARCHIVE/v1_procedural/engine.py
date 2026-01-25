from typing import Dict, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from backend.models import KillChainTask # Domain Models
from backend.app.models import Operative as OperativeDB, MissionLog as CommandLogDB 
from backend.infrastructure import ClusterOrchestrator
from backend.ai_core import NexusNPC, Persona
from backend.app.services.mission_engine import NexusStoryEngine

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
        
        # Initialize Infrastructure (Hive)
        self.orchestrator = ClusterOrchestrator()
        
        # Initialize AI (Brain)
        self.npc = NexusNPC()
        
        # Initialize Story Engine (FSM)
        self.story_engine = NexusStoryEngine()
        
        self._initialized = True

    async def handle_command(self, operative: OperativeDB, command_str: str, db: Session) -> dict:
        """
        Stateless Command Processor.
        Operative acts as the Context (loaded from DB by Router).
        """
        
        # CHECK FROZEN STATE (Mapped to DB Status)
        if operative.status == "SHADOW_BANNED": 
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
            
            # 1. Check if Nickname already exists
            from backend.app.models import Operative, MissionLog
            existing_op = db.query(Operative).filter(Operative.nickname == new_nick).first()
            
            if existing_op:
                # [SOUL TRANSFER PROTOCOL]
                # User is returning. We need to attach their old data to this new session ID.
                # Strategy: Move data from Old -> New, Rebind Logs, Delete Old.
                
                response_msg = [
                    f"Identity matched: {new_nick}",
                    "Reading memory segments...",
                ]
                
                # 1. EXTRACT DATA BEFORE DELETION
                # We must cache this because we need to delete the row to free the unique nickname
                # BEFORE we assign it to the current object.
                saved_stats = {
                    "role": existing_op.role,
                    "group_name": existing_op.group_name,
                    "level": existing_op.level,
                    "xp": existing_op.xp,
                    "alignment": existing_op.alignment,
                    "karma_score": existing_op.karma_score,
                    "current_story_node": existing_op.current_story_node,
                    "current_task_state": existing_op.current_task_state
                }
                old_id = existing_op.id
                
                # 2. REBIND LOGS
                # Move all logs from old_id to current operative.id
                db.query(MissionLog).filter(MissionLog.operative_id == old_id).update(
                    {MissionLog.operative_id: operative.id}
                )
                
                # 3. DELETE OLD & FLUSH
                # This ensures the nickname 'fabio' is free in the DB before we claim it.
                db.delete(existing_op)
                db.flush()
                
                # 4. UPDATE CURRENT SESSION
                operative.nickname = new_nick # Now safe to assign
                operative.status = "ACTIVE"
                
                # Restore Stats
                operative.role = saved_stats["role"]
                operative.group_name = saved_stats["group_name"]
                operative.level = saved_stats["level"]
                operative.xp = saved_stats["xp"]
                operative.alignment = saved_stats["alignment"]
                operative.karma_score = saved_stats["karma_score"]
                operative.current_story_node = saved_stats["current_story_node"]
                operative.current_task_state = saved_stats["current_task_state"]
                
                flag_modified(operative, "nickname")
                
                response_msg.append("Session restoration complete.")
                response_msg.append(f"Welcome back, Operative. [GROUP: {operative.group_name}]")
                
            else:
                # New User
                operative.nickname = new_nick
                operative.status = "ACTIVE"
                operative.group_name = "PLATEIA" # [NEW] Default Group
                flag_modified(operative, "nickname")
                flag_modified(operative, "status")
                response_lines = [
                    f"Identity confirmed: {new_nick}",
                    "Access Code: VERIFIED",
                    "Group Assignment: PLATEIA",
                    "Welcome, Operative."
                ]
                return { 
                    "lines": response_lines + ["", "Type 'help' for available commands."],
                    "phase_update": None
                }
            
            return {
                "lines": response_msg + ["", "Type 'help' for available commands."],
                "phase_update": None
            }

        response_lines = []
        phase_update = None
        cmd_lower = command_str.lower().strip()

        if not command_str or command_str.strip() == "":
             command_str = "continue"
             cmd_lower = "continue"

        # [NEW] NEXUS AI MODE INTERCEPTION
        # If operative is running in AI Mode and Status is ACTIVE, we route via LLM first.
        # Unless it's a direct system override (like legacy commands if we want mixed mode).
        # For now, we assume FULL AI MODE as requested.
        
        ai_override_response = None
        
        if operative.ai_mode and operative.status == "ACTIVE" and len(command_str) > 2:
            # OPTIMIZATION: Check if command is a direct system command.
            # If the user typed a valid command, NO NEED to ask AI.
            # This prevents unnecessary latency and offline failures.
            direct_commands = ["help", "ajuda", "status", "whoami", "missions", "historias", "hint", "pwd", "hive status", "cls", "clear", "limpar"]
            # Exclude 'abort' or exit commands if we want them to be direct too?
            # direct_commands.extend(["abort", "sair"])
            
            is_direct = cmd_lower in direct_commands or cmd_lower.startswith("tech ")
            
            if not is_direct:
                # We don't send very short commands like 'ls' or 'w' to AI if we want speed, 
                # but user requested "linked direct to LLM".
            
                context = {
                    "nickname": operative.nickname,
                    "status": operative.status,
                    "current_task": operative.current_task_state
                }
                
                # 1. Consult LLM
                ai_output = await self.npc.chat(command_str, Persona.NEXUS_OS, context=context)
                
                # 2. Try parse Command
                import json
                import re
                
                parsed_cmd = None
                parsed_payload = {}
                
                # Regex to find JSON block or raw JSON
                json_match = re.search(r'\{.*\}', ai_output, re.DOTALL)
                if json_match:
                    try:
                        data = json.loads(json_match.group(0))
                        if "cmd" in data:
                            parsed_cmd = data["cmd"]
                            parsed_payload = data # Keep full data
                            # We map the AI's interpreted command to our internal cmd_lower
                            cmd_lower = parsed_cmd.lower().strip()
                    except:
                        pass
                
                # If NO command found, the AI response IS the response.
                if not parsed_cmd:
                    ai_override_response = ai_output

        # [STEP 1] GLOBAL COMMANDS (Always Active)
        # These commands bypass mission logic to ensure the user is never stuck.
        
        # 1. Hive Status
        if cmd_lower == "hive status":
             status = "OFFLINE" if self.orchestrator.offline else "ONLINE"
             return {"lines": [f"Hive Status: {status}"], "phase_update": None}
        
        # 2. Clear Screen
        elif cmd_lower in ["cls", "clear", "limpar"]:
             return {"lines": ["__CLEAR_SIGNAL__"], "phase_update": None}
             
        # 3. PWD
        elif cmd_lower == "pwd":
             # [PERMISSION CHECK] Root Access
             if operative.group_name == "ROOT" or operative.nickname == "nexus_root":
                 location = "/root"
             else:
                 if operative.current_task_state:
                     location = "/ops/active"
                 else:
                     location = f"/home/{operative.nickname}"
             return {"lines": [f"current_dir: {location}"], "phase_update": None}

        # 4. Help (Global Manual)
        elif cmd_lower == "help" or cmd_lower == "ajuda":
            return {
                "lines": [
                "[NEXUS PROTOCOL v2.0] Available Commands:",
                "",
                "> hive status       : Check the connection to the Cyberdeck/Hive.",
                "> pwd               : Print working directory.",
                "> tech <query>      : Consult Victorino (Electronics Specialist).",
                "> hint              : Ask Phantom for a clue.",
                "> status            : Show your current Operative status.",
                "> missions          : List available Histories/Missions.",
                "> help              : Show this message.",
                "",
                "[AI MODE ACTIVE] You can speak naturally."
                ],
                "phase_update": None
            }

        # 5. Status
        elif cmd_lower == "status" or cmd_lower == "whoami":
             return {
                 "lines": [
                 f"OPERATIVE: {operative.nickname}",
                 f"GROUP: {operative.group_name}",
                 f"STATUS: {operative.status}",
                 f"ALIGNMENT: {operative.alignment}",
                 f"KARMA: {operative.karma_score}",
                 f"LEVEL: {operative.level}"
                 ],
                 "phase_update": None
             }

        # 6. Missions List
        elif cmd_lower == "missions" or cmd_lower == "historias":
             try:
                 # Retrieve Histories from DB with Eager Loading
                 from backend.app.models import Story
                 from sqlalchemy.orm import joinedload
                 
                 stories = db.query(Story).options(joinedload(Story.missions)).filter(Story.is_active == True).all()
                 # Debug check
                 print(f"DEBUG: Found {len(stories)} stories.")
                 
                 lines = ["AVAILABLE NARRATIVES:"]
                 for s in stories:
                     lines.append(f"- [{s.id}] {s.title}")
                     # Sort missions by title or logic if needed
                     for m in s.missions:
                         if m.is_active:
                             lines.append(f"  * {m.title} (Level: {m.required_level})")
                 if not stories:
                     lines.append("No active narratives found in the Archives.")
                 
                 # Exit current mission context if listing missions?
                 # Probably yes, to allow switching.
                 operative.current_task_state = {}
                 flag_modified(operative, "current_task_state")
                 
                 return {"lines": lines, "phase_update": "MENU_OPEN"}
             except Exception as e:
                 print(f"ERROR displaying missions: {e}")
                 return {"lines": [f"Error accessing Archives: {e}"], "phase_update": None}

        # [STEP 2] STORY ENGINE INTERCEPTION
        # Check if Operative is in a Mission
        task_state = operative.current_task_state or {}
        active_mission = task_state.get("active_mission")
        
        # If in mission, input goes to story engine (unless it was a global command above)
        if active_mission:
             # Global Escapes
             if cmd_lower in ["abort", "sair", "exit"]:
                 # Exit Mission
                 operative.current_task_state = {}
                 flag_modified(operative, "current_task_state")
                 return {
                     "lines": ["*** MISSION ABORTED ***", "Returning to Root Shell..."],
                     "phase_update": "ABORTED"
                 }
             
             # Delegate to FSM
             result = await self.story_engine.process_input(operative, command_str, self.npc)
             return result

        # [NEW] START MISSION COMMAND (from AI or direct)
        if cmd_lower == "load_mission":
             mission_id = parsed_payload.get("mission_id")
             if not mission_id:
                  # Maybe user typed "load_mission ep1" manually? Not supported yet.
                  return {"lines": ["Error: Missing mission_id."], "phase_update": None}
             
             # Start Mission
             operative.current_task_state = {"active_mission": mission_id}
             operative.current_story_node = None # Will default to start_node
             flag_modified(operative, "current_task_state")
             flag_modified(operative, "current_story_node")
             
             # Get Initial Text
             intro_text = await self.story_engine.get_current_text(operative, self.npc)
             
             return {
                 "lines": [f"LOADING MISSION: {mission_id}...", ""] + intro_text.split('\n'),
                 "phase_update": "MISSION_START"
             }

        # If AI gave a response (conversation) and NOT a command, we return it immediately.
        if ai_override_response:
             return {
                 "lines": ai_override_response.split('\n'),
                 "phase_update": None
             }

        # 7. AI: Tech (Victorino) - Global context
        # Check if we are here. If we are here, it means:
        # 1. Not a Global Command
        # 2. Not in a Mission (or Mission passed through? No, mission returns)
        # So this is CIVILIAN MODE or ROOT SHELL interactions.
        
        if cmd_lower.startswith("tech "):
            user_msg = command_str.replace("tech ", "").strip()
            # If not connected to AI?
            ai_resp = await self.npc.chat(user_msg, Persona.VICTORINO)
            return {"lines": [f"Victorino: {ai_resp}"], "phase_update": None}

        # 8. AI: Hint - Global context
        # If user asks hint outside a mission, Phantom gives general advice.
        if cmd_lower == "hint":
            context = {
                "nickname": operative.nickname,
                "status": operative.status,
                "current_task_state": operative.current_task_state,
                "karma": operative.karma_score
            }
            ai_resp = await self.npc.chat("O usuário pediu ajuda genérica. Dê uma dica sobre o sistema Nexus.", Persona.MENTOR, context=context)
            return {"lines": [f"Phantom: {ai_resp}"], "phase_update": None}
            
        # 9. Dynamic Mission Logic (KillChains) - LEGACY SUPPORT
        # Only if NOT in a Story Engine Mission
        # ... (Existing KillChain logic can stay or be removed. Keeping for backward compat if needed)
        
        if not active_mission:
             # ... (Existing KillChain logic)
            from backend.app.models import Task, Mission
            import json
            
            # Fetch relevant tasks
            available_tasks = db.query(Task).join(Task.missions).filter(Mission.is_active == True).all()
            
            task_hit = False
            
            for task_db in available_tasks:
                if not task_db.kill_chain_config:
                    continue
                
                config = task_db.kill_chain_config
                if isinstance(config, str):
                    try:
                        config = json.loads(config)
                    except:
                        continue
                
                mission_task = KillChainTask(task_id=task_db.id, config=config)
                
                # Check match
                # process_input usually checks regex match inside
                result = mission_task.process_input(operative, cmd_lower if parsed_cmd else command_str)
                
                if result["success"]:
                    task_hit = True
                    response_lines = result["output"]
                    phase_update = result.get("phase_update")
                    karma_update = result.get("karma_update", 0)
                    
                    if phase_update:
                        flag_modified(operative, "current_task_state")
                    if karma_update != 0:
                        operative.update_karma(karma_update)
                    
                    return {
                        "lines": response_lines,
                        "phase_update": phase_update
                    }
                    
        # If we reached here, and we have an AI response from earlier (Conversation), return it.
        # This handles random chat like "hello nexus"
        if ai_override_response:
             return {
                 "lines": ai_override_response.split('\n'),
                 "phase_update": None
             }
             
        # FALLBACK
        return {"lines": [f"Command not recognized: [{cmd_lower}]"], "phase_update": None}
