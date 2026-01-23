import json
from backend.app.database import SessionLocal
from backend.app.models import Mission, Task, Story
from backend.app.models.media import MediaTrack

def seed_db():
    db = SessionLocal()
    try:
        print("[SEEDER] SARCOPHAGUS PROTOCOL: Wiping active memory...")
        # WIPE TABLES (Order matters for FK)
        from sqlalchemy import text
        db.execute(text("DELETE FROM mission_tasks")) # Clear associations first
        db.query(Task).delete()
        db.query(Mission).delete()
        db.query(Story).delete()
        db.query(MediaTrack).delete()
        db.commit()
        
        print("[SEEDER] Synchronizing Narrative Database...")

        # --- 0. STORIES (The Arcs) ---
        print("[SEEDER] Creating Saga: DEV.2026")
        story_dev = Story(
            id="saga_dev2026",
            title="DEV.2026",
            description="The Operative's Journey: From Civilian to Orchestrator.",
            is_active=True
        )
        db.add(story_dev)
        db.flush() # Ensure ID availability

        # --- 3. DEV.2026 EPISODES (1-7) ---
        episodes_data = [
            ("op_dev2026_ep1", "Ep.1: BOOT SEQUENCE", "Who does not define themselves will be defined by the system.", [
                ("task_dev_1_1", "Minimal Identity", {"triggers": [{"pattern": "eu sou", "response": "IDENTITY CONSTRUCTED.", "next_phase": "COMPLETE", "karma": 1}]}),
                ("task_dev_1_2", "Direction of Desire", {"triggers": [{"pattern": "escolho", "response": "DESIRE VECTOR LOGGED.", "next_phase": "COMPLETE", "karma": 1}]}),
                ("task_dev_1_3", "Rule of Error", {"triggers": [{"pattern": "erro", "response": "FLAW ACCEPTED.", "next_phase": "COMPLETE", "karma": 2}]})
            ]),
            ("op_dev2026_ep2", "Ep.2: CEMETERY OF PLATFORMS", "Digital Ruins.", [
                ("task_dev_2_1", "Market Fall", {"triggers": [{"pattern": "morre", "response": "OBSERVATION LOGGED: DECAY.", "next_phase": "COMPLETE"}]}),
                ("task_dev_2_2", "Death of Social", {"triggers": [{"pattern": "social", "response": "CONNECTION LOST.", "next_phase": "COMPLETE"}]}),
                ("task_dev_2_3", "End of School", {"triggers": [{"pattern": "sentido", "response": "INSTITUTION OBSOLETE.", "next_phase": "COMPLETE"}]})
            ]),
            ("op_dev2026_ep3", "Ep.3: LIVING LIBRARY", "Stories are executed.", [
                ("task_dev_3_1", "Character Birth", {"triggers": [{"pattern": "nome", "response": "ENTITY SPAWNED.", "next_phase": "COMPLETE"}]}),
                ("task_dev_3_2", "Trait Card", {"triggers": [{"pattern": "proteger", "response": "TRAIT: GUARDIAN.", "next_phase": "COMPLETE"}]}),
                ("task_dev_3_3", "First Dialogue", {"triggers": [{"pattern": "voce", "response": "TURING TEST: PASSED?", "next_phase": "COMPLETE"}]})
            ]),
            ("op_dev2026_ep4", "Ep.4: TRIAL BY FIRE", "Governed by the machine.", [
                ("task_dev_4_1", "Formulation", {"triggers": [{"pattern": "problema", "response": "ISSUE DEFINED.", "next_phase": "COMPLETE"}]}),
                ("task_dev_4_2", "Operative Prompt", {"triggers": [{"pattern": "ia", "response": "INSTRUCTION SENT.", "next_phase": "COMPLETE"}]}),
                ("task_dev_4_3", "Correction", {"triggers": [{"pattern": "falha", "response": "OPTIMIZATION COMPLETE.", "next_phase": "COMPLETE"}]})
            ]),
            ("op_dev2026_ep5", "Ep.5: ECONOMY OF SOULS", "Fiction becomes survival.", [
                 ("task_dev_5_1", "Market Architect", {"triggers": [{"pattern": "mercado", "response": "EXCHANGE PROTOCOL.", "next_phase": "COMPLETE"}]}),
                 ("task_dev_5_2", "Ethics of Consciousness", {"triggers": [{"pattern": "pode", "response": "ETHICAL BOUNDARY SET.", "next_phase": "COMPLETE", "karma": 5}]}),
                 ("task_dev_5_3", "Final Decision", {"triggers": [{"pattern": "escolho", "response": "TRANSACTION COMMITTED.", "next_phase": "COMPLETE"}]})
            ]),
            ("op_dev2026_ep6", "Ep.6: SILENT OBSERVER", "Observation is post-human.", [
                 ("task_dev_6_1", "RECON", {"triggers": [{"pattern": "padrao", "response": "PATTERN RECOGNIZED.", "next_phase": "COMPLETE"}]}),
                 ("task_dev_6_2", "ANALYZE", {"triggers": [{"pattern": "elemento", "response": "CRITICAL NODE IDENTIFIED.", "next_phase": "COMPLETE"}]}),
                 ("task_dev_6_3", "EXECUTE", {"triggers": [{"pattern": "intervenho", "response": "INTERVENTION DEPLOYED.", "next_phase": "COMPLETE"}]}),
                 ("task_dev_6_4", "ADAPT", {"triggers": [{"pattern": "exige", "response": "SYSTEM EVOLVED.", "next_phase": "COMPLETE"}]})
            ]),
            ("op_dev2026_ep7", "Ep.7: JUDGMENT", "Welcome to Nexus.", [
                 ("task_dev_7_1", "Defense", {"triggers": [{"pattern": "provei", "response": "DEFENSE LOGGED.", "next_phase": "COMPLETE"}]}),
                 ("task_dev_7_2", "Existence", {"triggers": [{"pattern": "posso", "response": "EXISTENCE VALIDATED.", "next_phase": "COMPLETE"}]}),
                 ("task_dev_7_3", "Final Choice", {"triggers": [{"pattern": "escolho", "response": "UPLOADING CONSCIOUSNESS... WELCOME TO NEXUS.", "next_phase": "COMPLETE", "karma": 10}]})
            ])
        ]

        for ep_data in episodes_data:
            m_id, m_title, m_desc, tasks_data = ep_data
            
            if not db.query(Mission).filter_by(id=m_id).first():
                print(f"[SEEDER] Staging {m_title}...")
                mission = Mission(
                    id=m_id, title=m_title, description=m_desc,
                    required_level="HACKER" if "6" in m_id or "7" in m_id else "LAMMER",
                    type="MAIN", is_active=True,
                    story_id="saga_dev2026"
                )
                
                tasks = []
                for i, t_data in enumerate(tasks_data):
                    t_id, t_title, t_config = t_data
                    tasks.append(
                        Task(id=t_id, title=t_title, order=i+1, kill_chain_config=json.dumps(t_config))
                    )
                
                mission.tasks = tasks
                db.add(mission)

        # --- MEDIA INJECTION ---
        if not db.query(MediaTrack).first():
            print("[SEEDER] Uploading Media Assets...")
            tracks = [
                MediaTrack(id=1, title="PROTOCOL_SHANTY.mp3", genre="Sea Shanty", hint_context="Cooperação.", file_path="shanty_compute.mp3", associated_mission_id="op_genesis", is_hidden=False),
                MediaTrack(id=2, title="RAM_VOLATILE.mp3", genre="Rock", hint_context="Energia.", file_path="ram_sapo.mp3", associated_mission_id="op_hardware", is_hidden=False),
                MediaTrack(id=3, title="CAESAR_WHISPER.mp3", genre="Dark Ambient", hint_context="Criptografia.", file_path="caesar_cipher.mp3", associated_mission_id="op_caesar_cipher", is_hidden=False),
                MediaTrack(id=4, title="0x01_HISTORY_OF_MATH.mp3", genre="Educational", hint_context="Calculo.", file_path="history_math.mp3", associated_mission_id="op_intro", is_hidden=False),
                MediaTrack(id=5, title="0x02_ADA_PROTOCOL.wav", genre="Orchestral", hint_context="Ada.", file_path="ada_protocol.wav", associated_mission_id="op_intro", is_hidden=False)
            ]
            db.add_all(tracks)

        db.commit()
        print("[SEEDER] Content Injection Complete.")
    except Exception as e:
        print(f"[SEEDER] Error in Mission Seeding: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    from backend.app.database import init_db
    init_db()
    seed_db()
