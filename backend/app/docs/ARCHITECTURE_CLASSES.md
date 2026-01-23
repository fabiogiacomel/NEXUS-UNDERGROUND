# Nexus Architecture: Content Hierarchy

This document defines the data structures used by the **Nexus Orchestrator** to construct interactions and narrative flow.

## 1. Hierarchy Concept
The system follows a strict hierarchy to organize the narrative:
`Story` -> `Mission` -> `Task`

This allows for modular storytelling where Tasks can be reused across different Missions, and Missions can belong to larger Stories (Sagas).

---

## 2. Core Classes (`backend/app/models/content.py`)

### A. Story (The Saga)
*   **Definition**: A container for a grand narrative arc.
*   **Role**: Groups multiple Missions into a coherent sequence.
*   **Example**: `DEV.2026` (The awakening of the Operative).
*   **Attributes**:
    *   `id` (PK): Unique Identifier (e.g., `saga_dev2026`).
    *   `title`: Display name.
    *   `missions`: Relationship to `Mission` objects.

### B. Mission (The Operation/Episode)
*   **Definition**: A distinct chapter or objective within the Story.
*   **Role**: Defines the immediate context, required level, and theme.
*   **Attributes**:
    *   `id` (PK): e.g., `op_genesis`.
    *   `story_id`: FK linking to the parent Story.
    *   `required_level`: Minimum rank (e.g., `LAMMER`, `HACKER`).
    *   `type`: `MAIN` (Story), `SIDE` (Optional), `REDEMPTION` (Unban).
    *   `karma_impact`: Karma reward/penalty upon completion.
    *   `tasks`: Relationship to `Task` objects.

### C. Task (The Step)
*   **Definition**: An atomic unit of work or interaction.
*   **Role**: The actual "gameplay" or puzzle element.
*   **Behavior**:
    *   **Reusable**: A Task can belong to multiple Missions (Many-to-Many).
    *   **Kill Chain**: Defined by a JSON payload (`kill_chain_config`).
*   **Attributes**:
    *   `id` (PK): e.g., `task_red_pill`.
    *   `kill_chain_config` (JSON):
        *   `triggers`: Arrays of regex patterns (e.g., "who am i").
        *   `response`: The system/AI response text.
        *   `next_phase`: Output phase transition.
        *   `karma`: Specific alignment points for this action.

---

## 3. The Orchestrator
The **Nexus Orchestrator** (implemented in `NexusEngine`) allows the story to adapt:
1.  **Context Loading**: When an Operative acts, the Engine loads valid Tasks based on the current active Mission.
2.  **Pattern Matching**: It scans `kill_chain_config` for input triggers.
3.  **Dynamic Evolution**: Narrative paths can change based on `karma` accumulation or `StoryProgress`.

---

## 4. Database Schema (M2M)
We use an association table `mission_tasks` to link Missions and Tasks.

```python
mission_tasks = Table(
    'mission_tasks', Base.metadata,
    Column('mission_id', ForeignKey('missions.id')),
    Column('task_id', ForeignKey('tasks.id'))
)
```
This ensures we can "remix" existing Tasks into new Missions without duplicating code/data.
