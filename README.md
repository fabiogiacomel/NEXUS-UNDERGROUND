# NEXUS UNDERGROUND - SYSTEM PROTOCOLS

## 📡 SYSTEM ACCESS POINTS

| Interface | Role | URL | Description |
|-----------|------|-----|-------------|
| **UPLINK** | Operative (Mobile) | `http://[IP]:5173/uplink` | Interface de entrada. Boot, Registro e Execução de Missões. |
| **CENTRAL COMMAND** | Architect (Projector) | `http://[IP]:5173/central-command` | War Room. Mapa Tático, Telemetria e Painel do Regente (Conductor). |
| **SHADOW OPS** | SysAdmin (Mobile) | `http://[IP]:5173/shadow-ops` | Monitoramento em tempo real e Julgamento Ético (Add/Remove Karma). |
| **API DOCS** | Developer | `http://localhost:8000/docs` | Swagger Interface para testar Endpoints do Backend. |

### 🔑 Default Credentials
*   **Unit Code:** `777` (Default Alpha)
*   **Admin Access:** No auth required for local Shadow Ops/Central Command (yet).

### 🚀 Quick Start
### 🚀 Quick Start
1.  Run `scripts/windows/Start-NexusSystem.ps1`
2.  Open **Central Command** on the Projector.
3.  Create a Unit (e.g., "Alpha") in the **Conductor Panel**.
4.  Generate QR Code.
5.  Operatives scan and join via **Uplink**.

---

## 🛠️ ARCHITECTURE

*   **Backend:** Python / FastAPI / SQLAlchemy / Ollama
*   **Frontend:** Vue 3 / Vite
*   **Database:** SQLite (`nexus.db`)
*   **AI:** Ollama (Local LLM) -> `Nexus Zero`

## 📂 DIRECTORY STRUCTURE
*   `/backend` - API and Game Logic
*   `/frontend` - Vue Application
*   `/scripts` - Installation & Maintenance Scripts (Windows/Linux/Mac)
*   `/k8s` - Kubernetes Manifests (The Hive)
