<template>
  <div class="conductor-panel">
    <h2>WAR ROOM // CONDUCTOR</h2>
    
    <div class="panel-layout">
        <div class="control-col">
            <!-- UNIT SELECT -->
            <div class="control-group">
                <label>DEPLOYMENT UNIT</label>
                <div class="unit-selector">
                    <select v-model="selectedUnitId" @change="loadQR">
                        <option value="" disabled>SELECT UNIT</option>
                        <option v-for="u in units" :key="u.id" :value="u.id">
                            {{ u.callsign }} [{{ u.access_code }}]
                        </option>
                    </select>
                    <button class="action-btn-p" @click="loadQR">GENERATE</button>
                    <button class="add-btn" @click="showCreate = !showCreate">+</button>
                </div>
                
                <!-- CREATE UNIT FORM -->
                <div v-if="showCreate" class="create-form">
                    <input v-model="newUnitName" placeholder="CALLSIGN (ex: Alpha)" @keyup.enter="createUnit" />
                    <input v-model="newUnitCode" placeholder="ACCESS CODE (ex: 777)" @keyup.enter="createUnit" />
                    <button @click="createUnit">DEPLOY UNIT</button>
                </div>
            </div>

            <!-- MISSION SELECT -->
            <div class="control-group" :class="{ disabled: !selectedUnitId }">
                <label>MISSION SEQUENCE</label>
                <div class="mission-list">
                    <button 
                        v-for="m in missions" 
                        :key="m.id" 
                        :class="{ active: activeMission === m.id }"
                        @click="activateMission(m.id)"
                    >
                        {{ m.title }}
                    </button>
                </div>
            </div>
        </div>

        <!-- QR CODE PREVIEW -->
        <div class="qr-col">
            <label>TACTICAL LINK</label>
            <div v-if="qrUrl" class="qr-box">
                <img :src="qrUrl" alt="Unit QR Code" />
                <p>SCAN TO JOIN UNIT</p>
                <p class="unit-id">{{ selectedUnitId }}</p>
            </div>
            <div v-else class="qr-placeholder">
                <p>SELECT UNIT & CLICK GENERATE</p>
            </div>
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

// Dummy Data (replaced by API calls)
const units = ref([])
const missions = ref([])
const selectedUnitId = ref('')
const activeMission = ref('')
const qrUrl = ref('')

const showCreate = ref(false)
const newUnitName = ref('')
const newUnitCode = ref('')

onMounted(async () => {
    // Load Units
    await fetchUnits()
    await fetchMissions()
})

const host = window.location.hostname === 'localhost' ? 'http://localhost:8000' : `http://${window.location.hostname}:8000`

async function fetchUnits() {
    try {
        const res = await fetch(`${host}/api/v1/conductor/units`)
        units.value = await res.json()
        console.log("Units loaded:", units.value)
    } catch(e) { console.error(e) }
}

async function fetchMissions() {
    try {
        const res = await fetch(`${host}/api/v1/ops/missions`)
        missions.value = await res.json()
    } catch(e) { console.error(e) }
}

async function createUnit() {
    if (!newUnitName.value || !newUnitCode.value) return
    console.log("Creating Unit:", newUnitName.value)
    try {
        const res = await fetch(`${host}/api/v1/conductor/units`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                callsign: newUnitName.value,
                access_code: newUnitCode.value
            })
        })
        if (res.ok) {
            console.log("Unit Created!")
            const newUnit = await res.json()
            await fetchUnits()
            selectedUnitId.value = newUnit.id // Auto-select
            loadQR() // Auto-Generate
            showCreate.value = false
            newUnitName.value = ''
            newUnitCode.value = ''
        }
    } catch(e) { console.error(e) }
}

async function activateMission(missionId) {
    if (!selectedUnitId.value) return
    
    try {
        await fetch(`${host}/api/v1/conductor/units/${selectedUnitId.value}/deploy`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ mission_id: missionId })
        })
        activeMission.value = missionId
    } catch(e) { console.error(e) }
}

async function loadQR() {
    if (!selectedUnitId.value) return
    console.log("Generating QR for:", selectedUnitId.value)
    // IMPORTANT: Point to the actual NETWORK IP for the Uplink, not localhost if possible.
    // However, window.location.hostname is the best guess we have.
    const appUrl = `http://${window.location.hostname}:5173/uplink?unit=${selectedUnitId.value}`
    qrUrl.value = `${host}/api/v1/conductor/qrcode?url=${encodeURIComponent(appUrl)}`
}

</script>

<style scoped>
.conductor-panel {
    background: #111;
    border: 1px solid #333;
    padding: 20px;
    font-family: 'Courier New', monospace;
    color: #eee;
    margin-bottom: 20px;
}

h2 {
    color: #f60; /* Orange for Conductor */
    border-bottom: 2px solid #f60;
    padding-bottom: 10px;
    margin-bottom: 20px;
}

.panel-layout {
    display: flex;
    gap: 30px;
}

.control-col { flex: 2; }
.qr-col { flex: 1; display: flex; flex-direction: column; align-items: center; }

.control-group {
    margin-bottom: 20px;
}

label {
    display: block;
    color: #f60;
    font-weight: bold;
    margin-bottom: 10px;
}

.unit-selector {
    display: flex;
    gap: 10px;
}

select {
    flex: 1;
    background: #222;
    color: #fff;
    padding: 10px;
    border: 1px solid #444;
}

.add-btn {
    width: 40px;
    background: #f60;
    color: #000;
    border: none;
    font-weight: bold;
    cursor: pointer;
}

.action-btn-p {
    background: #444;
    color: #fff;
    border: 1px solid #666;
    cursor: pointer;
    font-weight: bold;
    padding: 0 10px;
}
.action-btn-p:hover { background: #f60; color: #000; }

.create-form {
    margin-top: 10px;
    display: flex;
    gap: 10px;
    background: #222;
    padding: 10px;
}
.create-form input {
    background: #000;
    border: 1px solid #444;
    color: #fff;
    padding: 5px;
}

.mission-list {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    gap: 10px;
}

.mission-list button {
    background: #222;
    border: 1px solid #444;
    color: #aaa;
    padding: 10px;
    cursor: pointer;
    text-align: left;
}

.mission-list button:hover {
    border-color: #f60;
    color: #fff;
}

.mission-list button.active {
    background: #f60;
    color: #000;
    font-weight: bold;
}

.disabled { opacity: 0.5; pointer-events: none; }

.qr-box img {
    width: 200px;
    height: 200px;
    border: 5px solid #fff;
}

.unit-id {
    color: #f60;
    margin-top: 5px;
}
</style>
