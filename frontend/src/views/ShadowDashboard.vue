<template>
  <div class="shadow-dashboard">
    <header>
      <h1>SHADOW OPS // <span class="blink">LIVE</span></h1>
      <div v-if="loading" class="spinner">SYNC...</div>
    </header>

    <main>
      <!-- SECTION 1: WATCHTOWER -->
      <section class="section">
        <h3>THE WATCHTOWER</h3>
        <LiveLog :logs="feed" />
      </section>

      <!-- SECTION 2: ROSTER -->
      <section class="section">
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
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import LiveLog from '../components/shadow/LiveLog.vue'
import OperativeList from '../components/shadow/OperativeList.vue'
import ActionSheet from '../components/shadow/ActionSheet.vue'

const API_HOST = `http://${window.location.hostname}:8000` // Using stable port

const roster = ref([])
const feed = ref([])
const loading = ref(false)
const selectedOp = ref(null)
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
  background: #000;
  min-height: 100vh;
  color: #ccc;
  padding: 20px;
  font-family: 'Roboto', sans-serif;
}

header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #333;
  padding-bottom: 15px;
  margin-bottom: 20px;
}

h1 { font-size: 1.2rem; color: #fff; letter-spacing: 2px; }
.blink { color: #f00; animation: blink 1s infinite; }
@keyframes blink { 50% { opacity: 0; } }

.section { margin-bottom: 30px; }
h3 { 
  font-size: 0.9rem; 
  color: #666; 
  margin-bottom: 10px; 
  text-transform: uppercase; 
  border-left: 3px solid #f00; 
  padding-left: 10px; 
}
</style>
