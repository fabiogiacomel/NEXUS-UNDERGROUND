<template>
  <StandardMissionLayout 
    :title="mission?.title || 'LOADING...'"
    :unread-messages="false"
  >
    <!-- SLOT: META INFO (Header) -->
    <template #header-meta>
       <div class="mission-meta" v-if="mission">
           <span class="meta-tag">OP: {{ mission.id }}</span>
           <span class="meta-tag">TASK: {{ currentTaskIndex + 1 }}/{{ mission.tasks.length }}</span>
           <span class="meta-tag phase-tag" :class="currentPhase.toLowerCase()">PHASE: {{ currentPhase }}</span>
       </div>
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

            <!-- NARRATIVE MODE (Story Tasks) -->
            <div v-if="isNarrative" class="phase-narrative fade-in">
                <div class="intel-box narrative-context">
                    <h3>>[NARRATIVE__STREAM]</h3>
                    <p class="situation">{{ currentTask.title }}</p>
                    <div class="log-viewer narrative-log">
                        <div v-for="(log, i) in missionLogs" :key="i" class="log-line">
                            <span class="timestamp">{{ log.time }}</span> {{ log.msg }}
                        </div>
                    </div>
                </div>

                <!-- Unified Terminal for Story -->
                <div class="terminal-wrapper" :class="{ processing }">
                    <div v-if="processing" class="processing-overlay">
                        <div class="spinner">PROCESSING NARRATIVE INPUT...</div>
                    </div>
                    <TuiInput 
                        v-model="terminalInput" 
                        placeholder="RESPOND TO THE SYSTEM..." 
                        :error="terminalError"
                        :disabled="processing"
                        @submit="executePayload"
                    />
                </div>
            </div>

            <!-- STANDARD KILL CHAIN MODE (Legacy) -->
            <div v-else>
                <!-- PHASE 1: RECON (INTEL) -->
                <div v-if="currentPhase === 'RECON'" class="phase-recon fade-in">
                    <div class="intel-box">
                        <h3>>[INTEL__REPORT]</h3>
                        <p class="situation">{{ currentTaskConfig?.intel?.situation || 'Awaiting Intel...' }}</p>
                        <div class="log-viewer">
                            <div v-for="(log, i) in (currentTaskConfig?.intel?.logs || [])" :key="i" class="log-line">
                                <span class="timestamp">{{ getLogTimestamp(i) }}</span> {{ log }}
                            </div>
                        </div>
                        <div class="tactical-question">
                            TIP: {{ currentTaskConfig?.intel?.tactical_question }}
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
                            v-for="vec in (currentTaskConfig?.vectors || [])" 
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
                    <p class="hint">Target Command: {{ currentTaskConfig?.payload?.target_cmd }}</p> 
                    
                    <div class="terminal-wrapper" :class="{ processing }">
                        <div v-if="processing" class="processing-overlay">
                            <div class="spinner">EXECUTING PAYLOAD...</div>
                        </div>
                        <TuiInput 
                            v-model="terminalInput" 
                            :placeholder="processing ? 'PROCESSING...' : 'ENTER PAYLOAD...'" 
                            :error="terminalError"
                            :disabled="processing"
                            @submit="executePayload"
                        />
                    </div>
                </div>
            </div>

            <!-- MISSION COMPLETE (Shared) -->
            <div v-if="currentPhase === 'COMPLETE'" class="phase-complete fade-in">
                <h2 class="text-accent">MISSION ACCOMPLISHED</h2>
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
const processing = ref(false)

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

const isNarrative = computed(() => {
    return !!currentTaskConfig.value?.triggers
})

const missionLogs = ref([]) // For narrative history

// Lifecycle
onMounted(async () => {
    const missionId = route.params.id
    const host = window.location.hostname === 'localhost' ? 'http://localhost:8000' : `http://${window.location.hostname}:8000`
    
    try {
        const res = await fetch(`${host}/api/v1/ops/mission/${missionId}`)
        if (res.ok) {
            mission.value = await res.json()
             // Check if already complete
             // (Logic to restore state could go here)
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
    const input = terminalInput.value.trim()
    if (!input || processing.value) return

    terminalError.value = ''
    processing.value = true
    
    // Add user input to logs if narrative
    if (isNarrative.value) {
        missionLogs.value.push({ time: getLogTimestamp(0), msg: `> ${input}` })
    }
    
    // SERVER-SIDE VALIDATION (NexusPlay Protocol)
    try {
        const host = window.location.hostname === 'localhost' ? 'http://localhost:8000' : `http://${window.location.hostname}:8000`
        
        const res = await fetch(`${host}/api/v1/game/command`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                mission_id: mission.value.id,
                command: input
            })
        })
        
        const data = await res.json()
        
        // Handle Output Lines
        if (data.output_lines && data.output_lines.length > 0) {
            if (isNarrative.value) {
                data.output_lines.forEach(line => {
                    missionLogs.value.push({ time: getLogTimestamp(0), msg: line })
                })
            }
        }
        
        // CHECK SUCCESS based on Phase Update
        if (data.phase_update) {
             if (isNarrative.value) {
                 missionLogs.value.push({ time: getLogTimestamp(0), msg: "[SYSTEM] OBJECTIVE COMPLETE." })
                 setTimeout(completeTask, 1500)
             } else {
                completeTask()
             }
        } else {
             // Fallback for KillChain without Phase Update (Legacy)
             const combined = (data.output_lines || []).join(" ").toUpperCase()
             if (combined.includes("SUCESSO") || combined.includes("SUCCESS") || combined.includes("CORRECT")) {
                 completeTask()
             } else {
                 if (!isNarrative.value) {
                    terminalError.value = data.output_lines?.[0] || "COMMAND FAILED"
                 }
             }
        }

    } catch (e) {
        console.error(e)
        terminalError.value = "UPLINK ERROR: " + e.message
    } finally {
        processing.value = false
        if (isNarrative.value) terminalInput.value = '' // Clear input
    }
}

function completeTask() {
    if (currentTaskIndex.value < mission.value.tasks.length - 1) {
        currentTaskIndex.value++
        currentPhase.value = 'RECON'
        terminalInput.value = ''
        terminalError.value = ''
        missionLogs.value = [] // Clear logs for next task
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
    border: 1px solid var(--border-color);
    padding: var(--space-4);
    background: transparent; /* Layout handles bg */
}

.alert-state {
    border-color: var(--color-danger);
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
    color: var(--color-danger);
    text-shadow: 0 0 10px var(--color-danger);
}

/* RECON */
.intel-box {
    background: rgba(0, 20, 0, 0.5);
    padding: var(--space-3);
    border-left: 3px solid var(--color-accent);
    margin-bottom: var(--space-4);
}

.log-viewer {
    background: var(--color-bg);
    padding: var(--space-2);
    font-family: var(--font-body);
    font-size: var(--font-base);
    margin: var(--space-2) 0;
    border: 1px solid var(--border-color);
}

.log-line {
    opacity: 0.8;
}

.timestamp {
    color: var(--color-info);
}

.tactical-question {
    margin-top: var(--space-2);
    font-style: italic;
    color: var(--color-text-secondary);
}

/* VECTOR */
.vector-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: var(--space-4);
    margin-top: var(--space-4);
}

.vector-card {
    background: var(--color-surface);
    border: 1px solid var(--border-color);
    padding: var(--space-4);
    color: var(--color-accent);
    font-family: var(--font-body);
    cursor: pointer;
    transition: all var(--transition-fast);
    text-align: left;
}

.vector-card:hover {
    background: var(--color-accent);
    color: var(--color-bg);
    transform: translateY(-2px);
    box-shadow: 0 0 15px var(--color-accent-glow);
}

/* PAYLOAD */
.terminal-wrapper {
    margin-top: var(--space-5);
    padding: var(--space-4);
    border: 1px solid var(--border-color);
    background: var(--color-bg);
    position: relative;
    overflow: hidden;
}
.terminal-wrapper.processing {
    pointer-events: none;
    opacity: 0.8;
}

.processing-overlay {
    position: absolute;
    top: 0; left: 0; width: 100%; height: 100%;
    background: rgba(0,0,0,0.5);
    z-index: 10;
    display: flex;
    align-items: center;
    justify-content: center;
}
.spinner {
    color: var(--color-accent);
    animation: pulse 1s infinite;
}

.hint {
    color: var(--color-text-muted);
    font-size: var(--font-sm);
    margin-bottom: var(--space-2);
}

/* NARRATIVE MODE */
.narrative-context {
    border-left: 3px solid var(--color-accent);
    background: rgba(0, 20, 0, 0.3);
}

.narrative-log {
    height: 300px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    justify-content: flex-end; /* Chat like bottom align */
}

/* ANIMATIONS */
.fade-in {
    animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
@keyframes shake { 0% { transform: translate(1px, 1px); } 10% { transform: translate(-1px, -2px); } 100% { transform: translate(0, 0); } }
@keyframes pulse { 50% { opacity: 0.5; } }

.action-btn {
    background: var(--color-accent);
    color: var(--color-bg);
    border: none;
    padding: var(--space-2) var(--space-4);
    font-weight: bold;
    cursor: pointer;
    font-family: var(--font-heading);
    font-size: var(--font-lg);
}
.action-btn:hover {
    box-shadow: 0 0 10px var(--color-accent);
}
</style>
