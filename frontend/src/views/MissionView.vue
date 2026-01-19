<template>
  <StandardMissionLayout 
    :title="mission?.title || 'LOADING...'"
    :unread-messages="false"
  >
    <!-- SLOT: META INFO (Header) -->
    <template #header-meta>
       <span v-if="mission">OP: {{ mission.id }} | TASK: {{ currentTaskIndex + 1 }}/{{ mission.tasks.length }} | PHASE: {{ currentPhase }}</span>
    </template>

    <!-- SLOT: INTEL (Left/Main Tab) -->
    <template #intel>
        <div v-if="loading" class="loading-screen">
            <p>ESTABLISHING SECURE LINK...</p>
        </div>

        <div v-else-if="mission" class="tactical-display" :class="{ 'alert-state': alertActive }">
            
            <!-- ALERT OVERLAY -->
            <div v-if="alertActive" class="alert-overlay">
                <h2>SECURITY ALERT TRIGGERED</h2>
                <p>SYSTEM LOCKDOWN: {{ lockdownTimer }}s</p>
            </div>

            <!-- PHASE 1: RECON (INTEL) -->
            <div v-if="currentPhase === 'RECON'" class="phase-recon fade-in">
                <div class="intel-box">
                    <h3>>[INTEL__REPORT]</h3>
                    <p class="situation">{{ currentTaskConfig.intel.situation }}</p>
                    <div class="log-viewer">
                        <div v-for="(log, i) in currentTaskConfig.intel.logs" :key="i" class="log-line">
                            <span class="timestamp">{{ getLogTimestamp(i) }}</span> {{ log }}
                        </div>
                    </div>
                    <div class="tactical-question">
                        TIP: {{ currentTaskConfig.intel.tactical_question }}
                    </div>
                </div>
                <button class="action-btn" @click="advancePhase('VECTOR')">
                    INITIATE VECTOR ANALYSIS >>
                </button>
            </div>

            <!-- PHASE 2: VECTOR (DECISION) -->
            <div v-if="currentPhase === 'VECTOR'" class="phase-vector fade-in">
                <h3>SELECT ATTACK VECTOR</h3>
                <div class="vector-grid">
                    <button 
                        v-for="vec in currentTaskConfig.vectors" 
                        :key="vec.id" 
                        class="vector-card"
                        @click="selectVector(vec)"
                    >
                        <div class="vector-icon">[{}]</div>
                        <div class="vector-label">{{ vec.label }}</div>
                    </button>
                </div>
            </div>

            <!-- PHASE 3: PAYLOAD (EXECUTION) -->
            <div v-if="currentPhase === 'PAYLOAD'" class="phase-payload fade-in">
                <h3>TERMINAL UPLINK ESTABLISHED</h3>
                <p class="hint">Target Command: {{ currentTaskConfig.payload.target_cmd }}</p> 
                
                <div class="terminal-wrapper">
                    <TuiInput 
                        v-model="terminalInput" 
                        :placeholder="'ENTER PAYLOAD...'" 
                        :error="terminalError"
                        @submit="executePayload"
                    />
                </div>
            </div>

            <!-- MISSION COMPLETE -->
            <div v-if="currentPhase === 'COMPLETE'" class="phase-complete fade-in">
                <h2>MISSION ACCOMPLISHED</h2>
                <p>Stand by for extraction...</p>
            </div>
        </div>

        <div v-else class="error-screen">
            <p>ERROR: MISSION DATA CORRUPTED.</p>
        </div>
    </template>

    <!-- SLOT: CHAT (Right/Second Tab) -->
    <template #chat>
        <MissionChat :mission-id="mission?.id" />
    </template>

  </StandardMissionLayout>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import TuiInput from '../components/uplink/TuiInput.vue'
import MissionChat from '../components/uplink/MissionChat.vue'
import StandardMissionLayout from '../components/uplink/StandardMissionLayout.vue'

const route = useRoute()
const router = useRouter()
const loading = ref(true)
const mission = ref(null)

// State
const currentTaskIndex = ref(0)
const currentPhase = ref('RECON') // RECON, VECTOR, PAYLOAD, COMPLETE
const alertActive = ref(false)
const lockdownTimer = ref(0)
const terminalInput = ref('')
const terminalError = ref('')

// Computed
const currentTask = computed(() => {
    if (!mission.value || !mission.value.tasks) return null
    return mission.value.tasks.sort((a,b) => a.order - b.order)[currentTaskIndex.value]
})

const currentTaskConfig = computed(() => {
    if (!currentTask.value) return null
    try {
        return JSON.parse(currentTask.value.kill_chain_config)
    } catch (e) {
        console.error("Invalid Task Config", e)
        return null
    }
})

// Lifecycle
onMounted(async () => {
    const missionId = route.params.id
    const host = window.location.hostname === 'localhost' ? 'http://localhost:8000' : `http://${window.location.hostname}:8000`
    
    try {
        const res = await fetch(`${host}/api/v1/ops/mission/${missionId}`)
        if (res.ok) {
            mission.value = await res.json()
        } else {
            console.error("Failed to load mission")
        }
    } catch (e) {
         console.error(e)
    } finally {
        loading.value = false
    }
})

// Methods
function getLogTimestamp(offset) {
    const d = new Date()
    d.setSeconds(d.getSeconds() - (10 - offset))
    return d.toISOString().split('T')[1].split('.')[0]
}

function advancePhase(phase) {
    currentPhase.value = phase
}

function selectVector(vec) {
    if (vec.type === 'NOISE') {
        triggerAlarm("NOISE DETECTED: " + vec.label)
    } else {
        console.log("Vector Accepted")
        currentPhase.value = "PAYLOAD"
    }
}

function triggerAlarm(msg) {
    alertActive.value = true
    lockdownTimer.value = 10
    console.warn(msg)
    
    const interval = setInterval(() => {
        lockdownTimer.value--
        if (lockdownTimer.value <= 0) {
            clearInterval(interval)
            alertActive.value = false
        }
    }, 1000)
}

async function executePayload() {
    // const target = currentTaskConfig.value.payload.target_cmd.toLowerCase().trim() // OLD CLIENT LOGIC
    const input = terminalInput.value.trim()
    
    if (!input) return

    terminalError.value = ''
    
    // SERVER-SIDE VALIDATION (NexusPlay Protocol)
    try {
        const host = window.location.hostname === 'localhost' ? 'http://localhost:8000' : `http://${window.location.hostname}:8000`
        
        // UI Feedback
        const originalLogs = currentTaskConfig.value.intel.logs || []
        // currentTaskConfig is computed/readonly usually, but we might want to push to a local log array
        // For now, let's just handle the success/fail state.
        
        const res = await fetch(`${host}/api/v1/game/command`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                mission_id: mission.value.id,
                command: input
            })
        })
        
        const data = await res.json()
        
        // Basic Output handling (flash output?)
        console.log("Command Output:", data.output_lines)
        
        // CHECK SUCCESS based on Phase Update
        // If the backend says we moved phase or completed, we advance.
        // OR if the output implies success. 
        // Ideally, the API should return a 'success' boolean field explicitly for the task 
        // or we infer it. 
        // In engine.py: if result["success"] is true/false. But handle_command returns lines/phase/karma.
        
        // Logic: If phase_update is present, it means we moved forward (or explicitly changed phase).
        // BUT for a strictly "Payload Execution" task, we expect to complete the task.
        
        // Let's assume if the backend didn't return an ERROR in lines, it might be good.
        // However, specifically for the "Payload" phase, we want to know if we completed the objective.
        
        // IMPROVEMENT: The engine currently just returns lines. 
        // We might need to parse lines for success OR rely on phase_update.
        // Let's check if phase_update is 'COMPLETE' or next phase name.
        if (data.phase_update) {
             completeTask()
        } else {
             // If no phase update, did we fail? or just run a command?
             // Check lines for keywords? Or maybe the engine needs to be smarter?
             // For now, let's fallback to: if output lines contain "SUCESSO" or "SUCCESS"
             const combined = data.output_lines.join(" ").toUpperCase()
             if (combined.includes("SUCESSO") || combined.includes("SUCCESS") || combined.includes("CORRECT")) {
                 completeTask()
             } else {
                 terminalError.value = data.output_lines[0] || "COMMAND FAILED"
             }
        }

    } catch (e) {
        console.error(e)
        terminalError.value = "UPLINK ERROR: " + e.message
    }
}

function completeTask() {
    if (currentTaskIndex.value < mission.value.tasks.length - 1) {
        currentTaskIndex.value++
        currentPhase.value = 'RECON'
        terminalInput.value = ''
        terminalError.value = ''
    } else {
        currentPhase.value = 'COMPLETE'
        setTimeout(() => {
             router.push('/dashboard')
        }, 3000)
    }
}

</script>

<style scoped>
/* Only mission specific styles remain here */
.tactical-display {
    flex: 1;
    position: relative;
    border: 1px solid #111;
    padding: 20px;
    background: transparent; /* Layout handles bg */
}

.alert-state {
    border-color: #f00;
    animation: shake 0.5s;
}

.alert-overlay {
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(255, 0, 0, 0.2);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    z-index: 100;
    color: #f00;
    text-shadow: 0 0 10px #f00;
}

/* RECON */
.intel-box {
    background: rgba(0, 20, 0, 0.5);
    padding: 15px;
    border-left: 3px solid #0f0;
    margin-bottom: 20px;
}

.log-viewer {
    background: #000;
    padding: 10px;
    font-family: 'VT323', monospace;
    font-size: 1.2rem;
    margin: 10px 0;
    border: 1px solid #333;
}

.log-line {
    opacity: 0.8;
}

.timestamp {
    color: #0aa;
}

/* VECTOR */
.vector-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 20px;
    margin-top: 20px;
}

.vector-card {
    background: #111;
    border: 1px solid #333;
    padding: 20px;
    color: #0f0;
    font-family: 'Courier New', monospace;
    cursor: pointer;
    transition: all 0.2s;
    text-align: left;
}

.vector-card:hover {
    background: #0f0;
    color: #000;
    transform: translateY(-2px);
    box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
}

/* PAYLOAD */
.terminal-wrapper {
    margin-top: 30px;
    padding: 20px;
    border: 1px solid #333;
    background: #000;
}

.hint {
    color: #555;
    font-size: 0.8rem;
    margin-bottom: 10px;
}

/* ANIMATIONS */
.fade-in {
    animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
@keyframes shake { 0% { transform: translate(1px, 1px); } 10% { transform: translate(-1px, -2px); } 100% { transform: translate(0, 0); } }

.action-btn {
    background: #0f0;
    color: #000;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
    cursor: pointer;
    font-family: 'VT323', monospace;
    font-size: 1.2rem;
}
.action-btn:hover {
    box-shadow: 0 0 10px #0f0;
}
</style>
