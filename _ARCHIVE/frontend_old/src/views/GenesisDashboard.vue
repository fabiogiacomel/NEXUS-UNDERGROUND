<template>
  <div class="dashboard-container">
    <div class="matrix-bg">
        <!-- Placeholder for Matrix Rain Canvas -->
        <div class="rain-overlay"></div>
    </div>

    <div class="content">
        <header>
            <h1 class="title">NEXUS: GENESIS PROTOCOL</h1>
            <div class="server-status">SERVER: <span class="online">ONLINE</span></div>
        </header>

        <div class="main-panel">
            <div class="library-link" @click="$router.push('/library')">
                LIBRARY
            </div>
            
            <div class="qr-section">
                <h3>SECURE UPLINK</h3>
                <img src="http://localhost:8000/api/genesis/qrcode" alt="QR Code" class="qr-code" />
                <p>SCAN TO JOIN</p>
            </div>

            <div class="recruitment-log">
                <div class="log-header">
                    <h3>RECRUITMENT LOG ({{ operatives.length }}/40)</h3>
                    <div class="filters">
                        <button 
                            @click="filter = 'ALL'" 
                            :class="{ active: filter === 'ALL' }"
                        >ALL</button>
                        <button 
                            @click="filter = 'VERIFIED'" 
                            class="text-accent"
                            :class="{ active: filter === 'VERIFIED' }"
                        >OK</button>
                        <button 
                            @click="filter = 'REJECTED'" 
                            class="text-danger"
                            :class="{ active: filter === 'REJECTED' }"
                        >NOK</button>
                    </div>
                </div>

                <ul class="log-list">
                    <li v-for="op in filteredOperatives" :key="op.nick" class="log-entry" :class="op.status.replace(/\./g, '')">
                        <span class="timestamp">[{{ op.time }}]</span>
                        <span class="nick">{{ op.nick }}</span>
                        <span class="status-tag">{{ op.status }}</span>
                    </li>
                </ul>
            </div>
        </div>
    </div>
  </div>
</template>

<script>
// We assume socket is available globally or we import it
import { io } from "socket.io-client";

export default {
  data() {
    return {
      socket: null,
      operatives: [],
      filter: 'ALL'
    }
  },
  computed: {
    filteredOperatives() {
        if (this.filter === 'ALL') return this.operatives
        // Filter logic relies on status string inclusion or exact match
        return this.operatives.filter(op => op.status.includes(this.filter) || (this.filter === 'VERIFIED' && op.status === 'GRANTED'))
    }
  },
  mounted() {
    this.socket = io('http://localhost:8000');
    
    this.socket.on('connect', () => {
        console.log("Dashboard Connected to Hive.");
    });

    this.socket.on('operative_joined', (data) => {
        this.addLog(data.nick, 'SCANNING...');
    });

    this.socket.on('operative_verified', (data) => {
        this.updateLog(data.nick, 'VERIFIED');
    });

    this.socket.on('operative_rejected', (data) => {
        this.updateLog(data.nick, 'REJECTED');
    });
  },
  methods: {
    addLog(nick, status) {
        const time = new Date().toLocaleTimeString();
        this.operatives.unshift({ nick, status, time });
    },
    updateLog(nick, newStatus) {
        const op = this.operatives.find(o => o.nick === nick);
        if (op) {
            op.status = newStatus;
        }
    }
  }
}
</script>

<style scoped>
.dashboard-container {
    background: var(--color-bg);
    color: var(--color-accent);
    font-family: var(--font-body);
    height: 100vh;
    overflow: hidden;
    position: relative;
}

.matrix-bg {
    position: absolute;
    top: 0; left: 0; width: 100%; height: 100%;
    background: linear-gradient(180deg, rgba(0,20,0,1) 0%, rgba(0,0,0,1) 100%);
    z-index: 0;
    opacity: 0.5;
}

.content {
    position: relative;
    z-index: 1;
    padding: var(--space-4);
    display: flex;
    flex-direction: column;
    height: 100%;
}

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2px solid var(--color-accent);
    padding-bottom: var(--space-3);
    margin-bottom: var(--space-4);
    flex-wrap: wrap;
    gap: var(--space-3);
}

.title { 
    font-size: var(--font-4xl); 
    letter-spacing: 5px; 
    text-shadow: 0 0 10px var(--color-accent-glow);
    margin: 0;
}

.online { color: var(--color-accent); font-weight: bold; animation: pulse 2s infinite; }

.main-panel {
    display: flex;
    flex: 1;
    gap: var(--space-6);
    overflow: hidden; /* Prevent full page scroll if inner scrolls */
}

/* Library Link (Vertical Strip) */
.library-link {
    writing-mode: vertical-rl;
    text-orientation: upright;
    background: var(--color-surface);
    border: 1px solid var(--color-accent);
    color: var(--color-accent);
    padding: var(--space-3);
    cursor: pointer;
    font-weight: bold;
    letter-spacing: 5px;
    transition: all var(--transition-normal);
    text-align: center;
    font-family: var(--font-heading);
}
.library-link:hover {
    background: var(--color-accent);
    color: var(--color-bg);
    box-shadow: 0 0 10px var(--color-accent-glow);
}

/* QR Section */
.qr-section {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border: 1px solid var(--border-color);
    padding: var(--space-4);
    background: rgba(0,0,0,0.4);
    min-width: 300px;
}

.qr-code {
    width: 100%;
    max-width: 400px;
    height: auto;
    border: 4px solid var(--color-accent);
    margin: var(--space-4) 0;
    box-shadow: 0 0 20px rgba(0, 255, 65, 0.1);
}

/* Log Section */
.recruitment-log {
    flex: 2;
    display: flex;
    flex-direction: column;
    border: 1px solid var(--border-color);
    padding: var(--space-4);
    background: rgba(0,0,0,0.6);
    overflow: hidden; /* Header stays, list scrolls */
}

.log-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-3);
    border-bottom: 1px solid var(--border-color);
    padding-bottom: var(--space-2);
}

.filters {
    display: flex;
    gap: var(--space-1);
}

.filters button {
    font-size: var(--font-xs);
    padding: var(--space-1) var(--space-2);
    border: 1px solid transparent;
    opacity: 0.5;
}

.filters button:hover,
.filters button.active {
    opacity: 1;
    border-color: currentColor;
    background: rgba(255,255,255,0.05);
}

.log-list {
    list-style: none;
    padding: 0;
    overflow-y: auto;
    flex: 1;
}

.log-entry {
    font-size: var(--font-lg);
    padding: var(--space-2);
    border-bottom: 1px solid #111;
    display: flex;
    justify-content: space-between;
    gap: var(--space-2);
}

.VERIFIED { color: var(--color-info); text-shadow: 0 0 5px var(--color-info); }
.REJECTED { color: var(--color-danger); text-decoration: line-through; opacity: 0.7; }
.SCANNING { color: var(--color-warning); }

@keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.5; } 100% { opacity: 1; } }

/* === RESPONSIVE === */
@media (max-width: 1024px) {
    .main-panel {
        flex-direction: column;
        overflow-y: auto; /* Enable page scroll on mobile */
    }
    
    .library-link {
        writing-mode: horizontal-tb;
        text-orientation: mixed;
        width: 100%;
        padding: var(--space-2);
    }
    
    .qr-section, .recruitment-log {
        min-width: auto;
        flex: none;
        height: auto;
    }

    .title {
        font-size: var(--font-2xl);
    }
    
    .log-entry {
        font-size: var(--font-base);
    }
}
</style>
