<template>
  <div class="mission-creator-overlay" @click.self="$emit('close')">
    <div class="creator-modal">
        <header>
            <h2>NEW OPERATION ORDER</h2>
            <button class="close-btn" @click="$emit('close')">X</button>
        </header>

        <div class="form-content">
            <!-- MISSION DETAILS -->
            <section class="mission-details">
                <h3>1. MISSION PROFILE</h3>
                <div class="input-group">
                    <label>OP CODENAME (ID)</label>
                    <input v-model="mission.id" placeholder="e.g. op_phantom_protocol" />
                </div>
                <div class="input-group">
                    <label>TITLE</label>
                    <input v-model="mission.title" placeholder="Operation Title" />
                </div>
                <div class="input-group">
                    <label>BRIEFING (DESCRIPTION)</label>
                    <textarea v-model="mission.description" rows="3"></textarea>
                </div>
                <div class="row">
                    <div class="input-group">
                        <label>REQ. LEVEL</label>
                        <select v-model="mission.required_level">
                            <option>LAMMER</option>
                            <option>SCRIPT_KIDDIE</option>
                            <option>HACKER</option>
                            <option>ELITE</option>
                        </select>
                    </div>
                </div>
            </section>

            <!-- TASKS EDITOR -->
            <section class="tasks-section">
                <div class="section-header">
                    <h3>2. TACTICAL TASKS ({{ mission.tasks.length }})</h3>
                    <button class="add-btn" @click="addTask">+ ADD TASK</button>
                </div>

                <div class="task-list">
                    <div v-for="(task, idx) in mission.tasks" :key="idx" class="task-card">
                        <div class="task-header">
                            <span>TASK #{{ idx + 1 }}</span>
                            <button class="del-btn" @click="removeTask(idx)">DEL</button>
                        </div>
                        <div class="input-group">
                            <label>ID</label>
                            <input v-model="task.id" placeholder="task_id" />
                        </div>
                        <div class="input-group">
                            <label>Title</label>
                            <input v-model="task.title" placeholder="Task Title" />
                        </div>
                        <div class="input-group">
                            <label>Kill Chain Config (JSON)</label>
                            <textarea v-model="task.kill_chain_config_str" class="code-editor" rows="5"></textarea>
                        </div>
                    </div>
                </div>
            </section>
        </div>

        <footer>
            <button class="cancel-btn" @click="$emit('close')">ABORT</button>
            <button class="create-btn" @click="submitMission" :disabled="loading">
                <span v-if="loading">TRANSMITTING...</span>
                <span v-else>INITIATE OPERATION</span>
            </button>
        </footer>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const emit = defineEmits(['close', 'created'])
const loading = ref(false)

const mission = ref({
    id: '',
    title: '',
    description: '',
    required_level: 'LAMMER',
    is_active: true,
    tasks: []
})

// Default Task Template
const taskTemplate = {
    id: '',
    title: '',
    order: 0,
    kill_chain_config_str: JSON.stringify({
        intel: {
            situation: "Target acquired.",
            logs: ["Scanning..."],
            tactical_question: "Identify entry point."
        },
        vectors: [
            { id: "v1", label: "SSH Brute Force", type: "ATTACK" },
            { id: "v2", label: "Social Engineering", type: "NOISE" }
        ],
        payload: {
            target_cmd: "nmap -sV target"
        }
    }, null, 2)
}

function addTask() {
    // Deep copy template
    const newTask = JSON.parse(JSON.stringify(taskTemplate))
    // Auto-gen ID suggestion
    const count = mission.value.tasks.length + 1
    newTask.id = `${mission.value.id}_task_${count}`
    mission.value.tasks.push(newTask)
}

function removeTask(idx) {
    mission.value.tasks.splice(idx, 1)
}

async function submitMission() {
    if (!mission.value.id || !mission.value.title) return alert("Missing Basic Info")
    
    loading.value = true
    try {
        // Prepare payload: Parse JSON config strings
        const payload = {
            ...mission.value,
            tasks: mission.value.tasks.map((t, idx) => ({
                id: t.id,
                title: t.title,
                order: idx + 1,
                kill_chain_config: JSON.parse(t.kill_chain_config_str) // Validate JSON here
            }))
        }

        const API_HOST = `http://${window.location.hostname}:8000`
        const res = await fetch(`${API_HOST}/api/v1/ops/mission`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })

        if (!res.ok) {
            const err = await res.json()
            throw new Error(err.detail || "Creation Failed")
        }

        alert("MISSION UPLOADED SUCCESSFULLY")
        emit('created')
        emit('close')

    } catch(e) {
        alert("ERROR: " + e.message)
    } finally {
        loading.value = false
    }
}
</script>

<style scoped>
.mission-creator-overlay {
    position: fixed;
    top: 0; left: 0; width: 100%; height: 100%;
    background: rgba(0,0,0,0.9);
    backdrop-filter: blur(5px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 99999; /* Above TacticalOverlay (9999) and Vuetify (2400) */
    padding: var(--space-4);
    pointer-events: auto;
}

.creator-modal {
    background: var(--color-bg);
    border: 1px solid var(--color-accent);
    width: 100%;
    max-width: 800px;
    height: 90vh; /* Max height */
    display: flex;
    flex-direction: column;
    box-shadow: 0 0 30px rgba(0, 255, 0, 0.1);
}

header {
    background: var(--color-surface);
    padding: var(--space-3);
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--border-color);
}

h2 { margin: 0; font-family: var(--font-heading); color: var(--color-accent); }
.close-btn { background: none; border: none; color: var(--color-text-muted); font-size: 1.5rem; cursor: pointer; }

.form-content {
    flex: 1;
    overflow-y: auto;
    padding: var(--space-4);
    display: flex;
    flex-direction: column;
    gap: var(--space-5);
}

section h3 {
    border-bottom: 1px solid var(--color-text-muted);
    padding-bottom: var(--space-2);
    margin-bottom: var(--space-3);
    color: var(--color-text-secondary);
    font-size: var(--font-lg);
}

.input-group {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
    margin-bottom: var(--space-3);
}

label { font-size: var(--font-xs); color: var(--color-text-muted); text-transform: uppercase; }

input, textarea, select {
    background: var(--color-surface);
    border: 1px solid var(--border-color);
    padding: var(--space-2);
    color: var(--color-text-primary);
    font-family: var(--font-body);
}
input:focus, textarea:focus { border-color: var(--color-accent); outline: none; }

.code-editor {
    font-family: 'Courier New', monospace;
    font-size: var(--font-sm);
    color: var(--color-info);
    background: #050510;
}

.tasks-section { margin-top: var(--space-2); }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: var(--space-3); }

.add-btn {
    background: var(--color-surface);
    border: 1px dashed var(--color-text-muted);
    color: var(--color-text-primary);
    padding: var(--space-1) var(--space-3);
    cursor: pointer;
}
.add-btn:hover { border-color: var(--color-accent); color: var(--color-accent); }

.task-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
}

.task-card {
    border: 1px solid var(--border-color);
    padding: var(--space-3);
    background: rgba(255,255,255,0.02);
}

.task-header {
    display: flex;
    justify-content: space-between;
    margin-bottom: var(--space-2);
    font-weight: bold;
    color: var(--color-warning);
}

.del-btn { color: var(--color-danger); background: none; border: none; cursor: pointer; font-size: var(--font-xs); }

footer {
    padding: var(--space-3);
    border-top: 1px solid var(--border-color);
    display: flex;
    justify-content: flex-end;
    gap: var(--space-3);
    background: var(--color-surface);
}

.cancel-btn { padding: var(--space-2) var(--space-4); background: transparent; border: 1px solid var(--color-text-muted); color: var(--color-text-muted); cursor: pointer; }
.create-btn { padding: var(--space-2) var(--space-4); background: var(--color-accent); color: var(--color-bg); border: none; font-weight: bold; cursor: pointer; }
.create-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
