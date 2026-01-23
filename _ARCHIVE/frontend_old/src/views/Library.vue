<template>
  <div class="alexandria-hub" @click="handleBackgroundClick">
    <!-- Immersive Layer -->
    <div class="viewport" :style="viewportStyle">
        <div class="map-container" :style="mapStyle">
            <img src="@/assets/alexandria_map.png" alt="Nexus Alexandria" class="world-map" />
            
            <!-- Dynamic Hotspots (Books) -->
            <!-- Only show these when zoomed into a region (Level 1 or 2) -->
            <transition-group name="fade">
                <div 
                    v-for="book in activeBooks" 
                    :key="book.id"
                    class="data-node"
                    :style="{ top: book.y + '%', left: book.x + '%' }"
                    @click.stop="focusBook(book)"
                    :class="{ 'focused': focusedBookId === book.id }"
                >
                    <div class="node-marker"></div>
                    <div class="node-label" v-if="zoomLevel >= 1">{{ book.id }}</div>
                    
                    <!-- Detail Popup (Level 2) -->
                    <div class="book-detail" v-if="focusedBookId === book.id">
                        <h3>{{ book.title }}</h3>
                        <p>{{ book.author }}</p>
                        <button class="read-btn" @click.stop="openGrimoire(book.id)">
                            [ OPEN_ARTIFACT ]
                        </button>
                    </div>
                </div>
            </transition-group>
            
            <!-- Region Markers (Level 0) -->
            <!-- Invisible click zones to trigger Zoom Level 1 -->
            <div v-if="zoomLevel === 0" class="region-zone" style="top: 20%; left: 20%; width: 60%; height: 60%;" @click.stop="zoomToRegion(50, 50)"></div>
        </div>
    </div>

    <!-- HUD Layer -->
    <div class="hud-overlay">
        <header>
            <div class="back-link" @click="$router.push('/dashboard')">
                &lt; EXIT SIMULATION
            </div>
            <h1>// NEXUS ALEXANDRIA</h1>
        </header>

        <div class="zoom-controls">
            <div class="level-indicator">DEPTH: {{ zoomLevel }}</div>
            <button @click="resetZoom" v-if="zoomLevel > 0">[ RESET VIEW ]</button>
        </div>
        
        <div v-if="loading" class="scanning-text">
            SCANNING ARCHIVES...
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(true)
const books = ref([])

// Zoom Engine State
const zoomLevel = ref(0) // 0=Overview, 1=Region, 2=Detail
const panX = ref(50) // Percentage 0-100
const panY = ref(50)
const focusedBookId = ref(null)

const API_URL = window.location.hostname === 'localhost' 
  ? 'http://localhost:8000/api/v1/library' 
  : `http://${window.location.hostname}:8000/api/v1/library`

// --- Lifecycle ---
onMounted(async () => {
    try {
        const res = await fetch(`${API_URL}/books`)
        if (res.ok) {
           const data = await res.json()
           // Distribute books randomly across the map for now (Simulation)
           // In real app, we'd hash ID to coords for consistency
           books.value = data.map((b, i) => ({
               ...b,
               x: 20 + (i * 15 % 70) + (Math.random() * 5), // Keep within 20-90%
               y: 30 + (i * 25 % 60) + (Math.random() * 5)
           }))
        }
    } catch (e) {
        console.error("Archive Link Failed", e)
    } finally {
        loading.value = false
    }
})

// --- Computed ---
const viewportStyle = computed(() => {
    return {
        // Just a container, maybe cursor changes
        cursor: zoomLevel.value === 0 ? 'zoom-in' : 'default'
    }
})

const mapStyle = computed(() => {
    let scale = 1
    let tx = 0
    let ty = 0
    
    if (zoomLevel.value === 0) {
        scale = 1
        tx = 0
        ty = 0
    } else if (zoomLevel.value >= 1) {
        scale = 3 // Significant zoom
        // Center around panX/panY
        // If pan is 50%, translate is 0. If pan is 0%, translate is +...
        // Formula: (50 - pan) * scale_factor roughly
        tx = (50 - panX.value) * (scale / 2) 
        ty = (50 - panY.value) * (scale / 2)
    }
    
    return {
        transform: `scale(${scale}) translate(${tx}%, ${ty}%)`,
        transition: 'transform 1s cubic-bezier(0.2, 0.8, 0.2, 1)'
    }
})

const activeBooks = computed(() => {
    // Show all nodes, but interactable ones might depend on zoom?
    // Let's show all for "sparkles" effect
    return books.value
})

// --- Actions ---
function handleBackgroundClick() {
    if (zoomLevel.value === 2) {
        // Zoom out to Region
        focusedBookId.value = null
        zoomLevel.value = 1
    } else if (zoomLevel.value === 1) {
        resetZoom()
    }
}

function zoomToRegion(x, y) {
    panX.value = x
    panY.value = y
    zoomLevel.value = 1
}

function focusBook(book) {
    if (zoomLevel.value < 1) {
        // If clicked from far away, zoom to it first
        panX.value = book.x
        panY.value = book.y
        zoomLevel.value = 1
        return
    }
    
    // Level 2 Focus
    panX.value = book.x
    panY.value = book.y
    zoomLevel.value = 2
    focusedBookId.value = book.id
}

function resetZoom() {
    zoomLevel.value = 0
    focusedBookId.value = null
    panX.value = 50
    panY.value = 50
}

function openGrimoire(id) {
    // Transition Effect?
    loading.value = true // Fake loading to show feedback
    setTimeout(() => {
        router.push(`/grimoire/${id}`)
    }, 500)
}

</script>

<style scoped>
.alexandria-hub {
    width: 100vw;
    height: 100vh;
    background: #000;
    overflow: hidden;
    position: relative;
    user-select: none;
}

.viewport {
    width: 100%;
    height: 100%;
    display: flex;
    justify-content: center;
    align-items: center;
}

.map-container {
    width: 100%; /* Or fixed aspect ratio */
    height: 100%;
    position: relative;
    /* Image will cover */
}

.world-map {
    width: 100%;
    height: 100%;
    object-fit: cover;
    opacity: 0.8;
    filter: contrast(1.2) brightness(0.8) sepia(0.3) hue-rotate(90deg); /* Cyber-Green Filter */
}

/* Nodes */
.data-node {
    position: absolute;
    width: 20px;
    height: 20px;
    transform: translate(-50%, -50%); /* Center on coords */
    cursor: pointer;
    z-index: 10;
    transition: all 0.5s;
}

.node-marker {
    width: 8px;
    height: 8px;
    background: #0f0;
    border-radius: 50%;
    box-shadow: 0 0 10px #0f0, 0 0 20px #0f0;
    animation: pulse 2s infinite;
}

.data-node:hover .node-marker {
    background: #fff;
    transform: scale(1.5);
}

.node-label {
    position: absolute;
    top: 15px;
    left: 50%;
    transform: translateX(-50%);
    font-family: 'Rubik', sans-serif;
    font-size: 0.6rem;
    color: #0f0;
    text-shadow: 0 0 2px #000;
    opacity: 0.8;
    pointer-events: none;
    white-space: nowrap;
}

.book-detail {
    position: absolute;
    bottom: 30px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(0, 10, 0, 0.9);
    border: 1px solid #0f0;
    padding: 1rem;
    width: 200px;
    text-align: center;
    box-shadow: 0 0 20px rgba(0, 255, 0, 0.3);
    z-index: 20;
    animation: floatUp 0.3s ease-out;
}

.book-detail h3 {
    color: #fff;
    font-family: 'Rajdhani', sans-serif;
    margin: 0 0 0.5rem 0;
    font-size: 1.1rem;
}

.read-btn {
    background: #0f0;
    color: #000;
    border: none;
    padding: 5px 10px;
    margin-top: 10px;
    cursor: pointer;
    font-weight: bold;
    font-family: 'Roboto Mono', monospace;
    width: 100%;
}
.read-btn:hover {
    background: #fff;
}

/* HUD */
.hud-overlay {
    position: absolute;
    top: 0; left: 0; width: 100%; height: 100%;
    pointer-events: none; /* Let clicks pass to map */
    z-index: 100;
}

header {
    pointer-events: auto;
    position: absolute;
    top: 0;
    width: 100%;
    padding: 1rem 2rem;
    display: flex;
    justify-content: space-between;
    background: linear-gradient(to bottom, rgba(0,0,0,0.8), transparent);
}

header h1 {
    color: #0f0;
    font-family: 'Rajdhani', sans-serif;
    margin: 0;
    text-shadow: 0 0 10px #0f0;
}

.back-link {
    color: #0ff;
    cursor: pointer;
    font-family: 'Roboto Mono', monospace;
}

.zoom-controls {
    position: absolute;
    bottom: 2rem;
    right: 2rem;
    pointer-events: auto;
    text-align: right;
}

.level-indicator {
    color: #0f0;
    font-family: 'Roboto Mono', monospace;
    margin-bottom: 0.5rem;
}

button {
    background: transparent;
    border: 1px solid #0f0;
    color: #0f0;
    padding: 5px 10px;
    cursor: pointer;
    font-family: 'Roboto Mono', monospace;
}
button:hover { background: rgba(0, 255, 0, 0.1); }

.scanning-text {
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    color: #0f0;
    font-family: 'Roboto Mono', monospace;
    font-size: 1.5rem;
    animation: blink 0.5s infinite;
}

@keyframes pulse { 50% { opacity: 0.5; transform: scale(0.8); } }
@keyframes floatUp { from { transform: translate(-50%, 10px); opacity: 0; } }
@keyframes blink { 50% { opacity: 0; } }
.fade-enter-active, .fade-leave-active { transition: opacity 0.5s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

</style>
