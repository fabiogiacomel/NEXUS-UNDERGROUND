<template>
  <div class="central-command">
    <!-- TOP BAR -->
    <header class="cmd-header">
      <div class="brand">NEXUS // CENTRAL COMMAND</div>
      <div class="system-clock">{{ time }}</div>
    </header>

    <!-- CONDUCTOR PANEL (WAR ROOM) -->
    <ConductorPanel />

    <!-- MAIN GRID -->
    <div class="grid-container">
      <!-- LEFT: STORY MAP -->
      <div class="panel story-panel">
            <StoryMap 
                ref="storyMap" 
                @node-update="updateNodeStatus"
                @node-moved="updateNodePosition"
            />
        </div>
        
        <div class="side-panel">
            <SquadTelemetry :roster="roster" />
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import StoryMap from '../components/command/StoryMap.vue'
import SquadTelemetry from '../components/command/SquadTelemetry.vue'
import ConductorPanel from '../components/command/ConductorPanel.vue'

// State
const time = ref('')
const nodes = ref([])
const API_HOST = `http://${window.location.hostname}:8000`

const storyMap = ref(null)
const roster = ref([])
let pollInterval

onMounted(() => {
    refreshAll()
    pollInterval = setInterval(refreshAll, 5000) 
    updateTime()
    setInterval(updateTime, 1000)
})

function updateTime() {
    const now = new Date()
    time.value = now.toLocaleTimeString('pt-BR', { hour12: false })
}


onUnmounted(() => {
    clearInterval(pollInterval)
})

async function refreshAll() {
    await Promise.all([fetchGraph(), fetchRoster()])
}

async function fetchGraph() {
    try {
        const res = await fetch(`${API_HOST}/api/v1/story/graph`)
        const data = await res.json()
        if (storyMap.value) {
            storyMap.value.refresh(data.nodes, data.edges)
        }
    } catch(e) { console.error(e) }
}

async function fetchRoster() {
     try {
        // Reuse Shadow Ops Endpoint for data
        const res = await fetch(`${API_HOST}/api/v1/shadow/ops/live`)
        const data = await res.json()
        roster.value = data.roster
    } catch(e) { console.error(e) }
}

async function updateNodeStatus({ id, status }) {
    try {
        await fetch(`${API_HOST}/api/v1/story/update`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ id, status }) // Positions omitted to preserve current state
        })
        fetchGraph()
    } catch(e) {
        alert("Command Failed")
    }
}

async function updateNodePosition({ id, position }) {
    // Optimistic update is already handled by VueFlow local state
    // We just need to save it so the next poll doesn't revert it
    try {
        await fetch(`${API_HOST}/api/v1/story/update`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ 
                id, 
                position_x: position.x, 
                position_y: position.y,
                status: null // Keep existing status
            }) 
        })
        // No need to fetchGraph immediately, wait for poll
    } catch(e) {
        console.error("Failed to save position", e)
    }
}
</script>

<style scoped>
.central-command {
    background: var(--color-bg);
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    color: var(--color-text-primary);
    font-family: var(--font-heading);
    display: flex;
    flex-direction: column;
}


.grid-container {
    display: flex;
    flex: 1;
    overflow: hidden;
    flex-direction: column; /* Mobile first stack */
}

@media (min-width: 1024px) {
    .grid-container {
        flex-direction: row;
    }
}

.story-panel {
    flex: 2;
    border-right: 1px solid var(--border-color);
    position: relative;
    background: var(--color-bg);
    min-height: 50vh; /* Force height on mobile */
}

.side-panel {
    flex: 1;
    background: var(--color-surface);
    border-left: 1px solid var(--border-color);
    overflow-y: auto;
}

.system-clock {
    color: var(--color-warning);
    font-family: var(--font-body);
    font-size: var(--font-lg);
}

.brand { 
    font-size: var(--font-xl); 
    letter-spacing: 3px; 
    color: var(--color-accent); 
    text-shadow: 0 0 10px var(--color-accent-glow); 
}

.cmd-header {
    height: 60px;
    background: var(--color-surface);
    border-bottom: 2px solid var(--color-accent);
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 var(--space-5);
}
</style>
