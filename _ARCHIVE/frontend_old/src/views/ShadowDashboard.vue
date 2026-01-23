<template>
  <div class="shadow-dashboard">
    <header>
      <h1>SHADOW OPS // <span class="blink">LIVE</span></h1>
      <div class="header-controls">
          <button class="create-btn" @click="showCreator = true">
            <span class="icon">+</span> NEW OP
          </button>
          <div v-if="loading" class="spinner active">SYNC...</div>
      </div>
    </header>

    <main class="dashboard-grid">
      <!-- SECTION 1: WATCHTOWER -->
      <section class="section watchtower-panel">
        <h3>THE WATCHTOWER</h3>
        <LiveLog :logs="feed" />
      </section>

      <!-- SECTION 2: ROSTER -->
      <section class="section roster-panel">
        <h3>OPERATIVE ROSTER ({{ roster.length }})</h3>
        <OperativeList 
          :operatives="roster" 
          @select="openGavel" 
        />
      </section>
    </main>

    <!-- ACTION MODAL -->
    <ActionSheet 
      v-if="selectedOp" 
      :operative="selectedOp" 
      @close="selectedOp = null"
      @judge="executeJudgement"
    />

    <!-- MISSION CREATOR MODAL -->
    <MissionCreator 
        v-if="showCreator"
        @close="showCreator = false"
        @created="fetchData" 
    />
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import LiveLog from '../components/shadow/LiveLog.vue'
import OperativeList from '../components/shadow/OperativeList.vue'
import ActionSheet from '../components/shadow/ActionSheet.vue'
import MissionCreator from '../components/shadow/MissionCreator.vue'

const API_HOST = `http://${window.location.hostname}:8000` // Using stable port

const roster = ref([])
const feed = ref([])
const loading = ref(false)
const selectedOp = ref(null)
const showCreator = ref(false)
let pollInterval

onMounted(() => {
  fetchData()
  pollInterval = setInterval(fetchData, 2000) // 2s Polling
})

onUnmounted(() => {
  clearInterval(pollInterval)
})

async function fetchData() {
  try {
    const res = await fetch(`${API_HOST}/api/v1/shadow/ops/live`)
    if (!res.ok) return
    const data = await res.json()
    roster.value = data.roster
    feed.value = data.feed
  } catch (e) {
    console.error("Shadow Sync Failed", e)
  }
}

function openGavel(op) {
  selectedOp.value = op
}

async function executeJudgement({ opId, action }) {
  loading.value = true
  try {
    const res = await fetch(`${API_HOST}/api/v1/shadow/ops/${opId}/judge`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: action, amount: 10 })
    })
    
    if (res.ok) {
       selectedOp.value = null
       fetchData() // Instant Refresh
    }
  } catch (e) {
    alert("Judgement Failed: " + e.message)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.shadow-dashboard {
  background: var(--color-bg);
  min-height: 100vh;
  color: var(--color-text-secondary);
  padding: var(--space-4);
  font-family: var(--font-body);
}

header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--border-color);
  padding-bottom: var(--space-3);
  margin-bottom: var(--space-4);
}

.header-controls {
    display: flex;
    align-items: center;
    gap: var(--space-3);
}

.create-btn {
    background: var(--color-accent);
    color: var(--color-bg);
    border: none;
    padding: var(--space-2) var(--space-3);
    font-weight: bold;
    font-family: var(--font-heading);
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: var(--space-2);
    transition: all var(--transition-fast);
}
.create-btn:hover {
    box-shadow: 0 0 10px var(--color-accent);
    transform: translateY(-2px);
}
.icon { font-size: 1.2em; line-height: 1; }

h1 { 
    font-size: var(--font-2xl); 
    color: var(--color-text-primary); 
    letter-spacing: 2px;
    margin: 0;
}
.blink { color: var(--color-danger); animation: blink 1s infinite; }
@keyframes blink { 50% { opacity: 0; } }

.spinner {
    color: var(--color-info);
    font-weight: bold;
    animation: pulse 1s infinite;
}

/* GRID LAYOUT */
.dashboard-grid {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
}

@media (min-width: 1024px) {
    .dashboard-grid {
        display: grid;
        grid-template-columns: 2fr 1fr; /* Watchtower wider */
        gap: var(--space-6);
        height: calc(100vh - 120px);
    }
    
    .section {
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }
}

h3 { 
  font-size: var(--font-sm); 
  color: var(--color-text-muted); 
  margin-bottom: var(--space-2); 
  text-transform: uppercase; 
  border-left: 3px solid var(--color-danger); 
  padding-left: var(--space-2); 
  letter-spacing: 1px;
}
</style>
