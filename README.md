# NEXUS UNDERGROUND [v2.0]

> "The Grid is alive. We are the ghosts in the machine."

**Nexus Underground** is an immersive, terminal-based hacking simulator powered by a local Large Language Model (LLM) and a deterministic Story Engine. It blends narrative storytelling with real-world cybersecurity concepts.

---

## 🏗️ SYSTEM ARCHITECTURE (OPS-STD-v2.0)

The system runs entirely in a containerized environment (Docker), ensuring consistency and isolation.

*   **Core (Backend):** Python 3.9 + FastAPI (Asynchronous Engine)
*   **Shell (Frontend):** Vue 3 + Vite + Xterm.js (Cyberpunk Interface)
*   **Memory (Database):** PostgreSQL 16 + pgvector (Data & Vector Store)
*   **Brain (AI):** Ollama (Running `llama3.1`)
*   **Narrative:** Custom FSM (Finite State Machine) Engine powered by JSON "Cartridges".

---

## 🚀 GETTING STARTED

### Prerequisites
*   Docker & Docker Compose
*   A soul willing to hack.

### Deployment (Windows/Linux)
1.  **Initialize the System:**
    ```powershell
    ./scripts/windows/Nexus-Console.ps1
    # or
    docker compose up --build -d
    ```
2.  **Access the Shell:**
    Open `http://localhost:5173` in your browser.
3.  **Identify Yourself:**
    Type your nickname to log in.
    *   *First time?* You will be registered as a CIVILIAN.
    *   *Returning?* Your stats and session will be restored.

---

## 🌌 STORY ENGINE (FSM)

The narrative is driven by the **Nexus Story Engine**, a hybrid system that combines deterministic logic with AI improvisation.

1.  **The "Cartridge" (JSON):** Missions are defined in strict JSON files (`backend/app/data/missions/`). They act as the "rails" of the story, defining states, valid inputs, and transitions.
2.  **The "Renderer" (AI):** The AI (NexusNPC) reads the static text from the JSON and "performs" it, rewriting the output to match the persona (e.g., Victorino, Phantom) and the current context.
3.  **The "Controller" (Logic):** Python code handles the state transitions, ensuring the user cannot break the game logic, while the AI ensures the user never gets bored.

---

## 📡 COMMAND REFERENCE

| Command | Description |
| :--- | :--- |
| `help` | Lists available commands. |
| `missions` | Lists available narrative episodes (e.g., Ep.1 Boot Sequence). |
| `status` | Shows your current Operative profile (XP, Karma, Group). |
| `tech <query>` | Asks 'Victorino' (Electronics Expert) for technical help. |
| `hint` | Asks 'Phantom' (Hacker Mentor) for a tactical clue. |
| `cls` / `clear` | Wipes the terminal screen. |
| `load_mission` | (Hidden) Triggered by AI to start a narrative sequence. |

---

## 📂 PROJECT STRUCTURE

*   `backend/` - The Brain (FastAPI, Engine, AI integration).
*   `frontend/` - The Visage (Vue, Terminal Emulator).
*   `_ARCHIVE/` - Legacy systems (v1.0) and deprecated assets.
*   `scripts/` - Maintenance and deployment utilities.
*   `docker-compose.yml` - Infrastructure definition.

---

*System Version: 2.0.1 (Genesis Update)*
*Status: ONLINE*
