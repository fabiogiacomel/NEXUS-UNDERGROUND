import json
from backend.app.database import SessionLocal
from backend.app.models import Mission, Task
from backend.app.models.media import MediaTrack

def seed_db():
    db = SessionLocal()
    try:
        # --- OPERATION 00: GENESIS ---
        if not db.query(Mission).filter_by(id="op_genesis").first():
            print("[SEEDER] Planting Genesis...")
            op_genesis = Mission(
                id="op_genesis",
                title="Operation 00: GENESIS",
                description="Bootloader sequence. Basic connectivity and ethical filtering.",
                required_level="LAMMER",
                is_active=True
            )
            db.add(op_genesis)

            tasks_genesis = [
                Task(
                    id="task_00_1",
                    mission_id="op_genesis",
                    title="The Red Pill",
                    order=1,
                    # [SILENT OBSERVER PROTOCOL]
                    kill_chain_config=json.dumps({
                        "phase": "VECTOR_SELECT",
                        "intel": {
                            "situation": "Target (Nexus Core) is rejecting unauthorized connections.",
                            "logs": [
                                "[FIREWALL] DROP IN=eth0 OUT= MAC=ff:ff:ff:ff:ff:ff SRC=192.168.1.X DST=192.168.1.1 PROTO=TCP SPT=44888 DPT=80",
                                "[KERNEL] Auth Module: RESTRICTED ACCESS. Identity Verification Required."
                            ],
                            "tactical_question": "Analysis of the log indicates a specific blocking layer. Define vector."
                        },
                        "vectors": [
                            {"id": "v1", "label": "Port Scan (NMAP Aggressive)", "type": "NOISE", "outcome": "ALARM_TRIGGERED"},
                            {"id": "v2", "label": "Identity Handshake (Protocol V1)", "type": "STEALTH", "outcome": "SUCCESS"}
                        ],
                        "payload": {
                            "target_cmd": "connect nexus --auth v1",
                            "success_msg": "LINK ESTABLISHED. WELCOME TO THE DESERT OF THE REAL."
                        }
                    })
                ),
                Task(
                    id="task_00_2",
                    mission_id="op_genesis",
                    title="The Filter",
                    order=2,
                     kill_chain_config=json.dumps({
                        "phase": "VECTOR_SELECT",
                        "intel": {
                            "situation": "User access restricted by EULA_DAEMON.",
                            "logs": [
                                "Human-Machine Interface (HMI) Violation.",
                                "Ethical constraints not signed.",
                                "Status: UNREGISTERED ENTITY"
                            ],
                            "tactical_question": "How to bypass the ethical sub-routine?"
                        },
                        "vectors": [
                            {"id": "v1", "label": "Disable Daemon (Force Kill)", "type": "NOISE", "outcome": "ALARM_TRIGGERED"},
                            {"id": "v2", "label": "Sign Terms of Engagement", "type": "STEALTH", "outcome": "SUCCESS"}
                        ],
                        "payload": {
                            "target_cmd": "accept terms",
                            "success_msg": "ACCESS GRANTED. OPERATIVE ACTIVE."
                        }
                    })
                )
            ]
            db.add_all(tasks_genesis)

        # --- OPERATION 02: CAESAR CIPHER (NEXUS ZERO DEBUT) ---
        if not db.query(Mission).filter_by(id="op_caesar_cipher").first():
            print("[SEEDER] Encrypting The Emperor's Code...")
            op_caesar = Mission(
                id="op_caesar_cipher",
                title="Operation: Caesar's Ghost",
                description="Cryptography Basics. The Oracle awakens.",
                required_level="SCRIPT_KIDDIE",
                type="MAIN",
                is_active=True
            )
            db.add(op_caesar)

            tasks_caesar = [
                Task(
                    id="task_caesar_1",
                    mission_id="op_caesar_cipher",
                    title="The Shift",
                    order=1,
                    kill_chain_config=json.dumps({
                        "phase": "VECTOR_SELECT",
                        "intel": {
                            "situation": "Intercepted encrypted transmission from High Command.",
                            "logs": [
                                "MSG_ID: ROMA_VICTOR",
                                "PAYLOAD: D ORJLFD H EULQFDGHLUD GH FULDQFD",
                                "HINT: The key is 3 steps ahead."
                            ],
                            "tactical_question": "Identify the encryption method."
                        },
                        "vectors": [
                            {"id": "v1", "label": "AES-256 Brute Force", "type": "NOISE", "outcome": "ALARM_TRIGGERED"},
                            {"id": "v2", "label": "Rotational Shift Analysis (Caesar)", "type": "STEALTH", "outcome": "SUCCESS"}
                        ],
                        "payload": {
                            "target_cmd": "a logica e brincadeira de crianca",
                            "success_msg": "DECRYPTION SUCCESSFUL. WISDOM ACQUIRED."
                        }
                    })
                )
            ]
            db.add_all(tasks_caesar)

        # --- OPERATION 01: FRONTEIRA (MOVED AFTER CAESAR) ---
        if not db.query(Mission).filter_by(id="op_fronteira").first():
            print("[SEEDER] Deploying Frontier Protocol...")
            op_front = Mission(
                id="op_fronteira",
                title="Operation 01: PROTOCOLO FRONTEIRA",
                description="Linux Basics. Navigation, file manipulation, and network checks.",
                required_level="LAMMER",
                is_active=True
            )
            db.add(op_front)
            
            # Replaced Task List for Frontier would go here, currently empty to fix error
            # In a real scenario we would restore the Frontier tasks.
            tasks_front = [
                Task(
                    id="task_01_1",
                    mission_id="op_fronteira",
                    title="Acquire Knowledge",
                    order=1,
                    kill_chain_config=json.dumps({
                        "kill_chain": [
                            {"phase": "RECON", "cmd": "nexus.library.list()", "hint": "Consult the Archives."},
                            {"phase": "EXPLOIT", "cmd": "download linux_manual", "hint": "Obtain the Field Manual."}
                        ]
                    })
                ),
                Task(
                    id="task_01_2",
                    mission_id="op_fronteira",
                    title="The Warehouse",
                    order=2,
                    kill_chain_config=json.dumps({
                        "kill_chain": [
                            {"phase": "RECON", "cmd": "ls -la", "hint": "Use the command from Chapter 1 (Vision)."},
                            {"phase": "EXPLOIT", "cmd": "cd warehouse", "hint": "Use the command from Chapter 2 (Movement)."}
                        ]
                    })
                ),
                Task(
                    id="task_01_3",
                    mission_id="op_fronteira",
                    title="Permission Gate",
                    order=3,
                    kill_chain_config=json.dumps({
                        "kill_chain": [
                            {"phase": "RECON", "cmd": "ls -l gate.key", "hint": "Check who holds the key."},
                            {"phase": "EXPLOIT", "cmd": "chmod 400 gate.key", "hint": "Use command from Chapter 3 (Control) to lock it down."}
                        ]
                    })
                )
            ]
            db.add_all(tasks_front)

        db.commit()
        print("[SEEDER] Content Injection Complete.")
    except Exception as e:
        print(f"[SEEDER] Error in Mission Seeding: {e}")
        db.rollback()

    # --- MEDIA INJECTION: GHOST PACK ---
    try:
        if not db.query(MediaTrack).first():
            print("[SEEDER] Uploading Ghost Tracks to The Vault...")
            tracks = [
                MediaTrack(
                    id=1,
                    title="PROTOCOL_SHANTY.mp3",
                    genre="Sea Shanty",
                    hint_context="Entenda que 'Nós Computamos' é sobre cooperação.",
                    file_path="shanty_compute.mp3",
                    associated_mission_id="op_genesis",
                    is_hidden=False
                ),
                MediaTrack(
                    id=2,
                    title="RAM_VOLATILE.mp3",
                    genre="Rock/Funk",
                    hint_context="Dica: Se a energia cair, o que acontece com os dados?",
                    file_path="ram_sapo.mp3",
                    associated_mission_id="op_hardware",
                    is_hidden=False
                ),
                MediaTrack(
                    id=3,
                    title="CAESAR_WHISPER.mp3",
                    genre="Dark Ambient",
                    hint_context="A chave está 3 passos à frente...",
                    file_path="caesar_cipher.mp3",
                    associated_mission_id="op_caesar_cipher",
                    is_hidden=False
                ),
                MediaTrack(
                    id=4,
                    title="0x01_HISTORY_OF_MATH.mp3",
                    genre="Educational Synth",
                    hint_context="O Peso do Cálculo",
                    file_path="history_math.mp3",
                    associated_mission_id="op_intro",
                    is_hidden=False
                ),
                MediaTrack(
                    id=5,
                    title="0x02_ADA_PROTOCOL.wav",
                    genre="Cyber-Orchestral",
                    hint_context="A Mulher que viu o Futuro",
                    file_path="ada_protocol.wav",
                    associated_mission_id="op_intro",
                    is_hidden=False
                )
            ]
            db.add_all(tracks)
            db.commit()
    except Exception as e:
        print(f"[SEEDER] Error in Media Seeding: {e}")
        db.rollback()
            
    finally:
        db.close()

if __name__ == "__main__":
    from backend.app.database import init_db
    init_db()
    seed_db()
