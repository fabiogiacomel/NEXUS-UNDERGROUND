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
                <h3>RECRUITMENT LOG ({{ operatives.length }}/40)</h3>
                <ul>
                    <li v-for="op in operatives" :key="op.nick" class="log-entry" :class="op.status">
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
      operatives: []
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
    background: #000;
    color: #0f0;
    font-family: 'Courier New', monospace;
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
    padding: 2rem;
    display: flex;
    flex-direction: column;
    height: 100%;
}

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2px solid #0f0;
    padding-bottom: 1rem;
    margin-bottom: 2rem;
}

.title { font-size: 3rem; letter-spacing: 5px; text-shadow: 0 0 10px #0f0; }
.online { color: #0f0; font-weight: bold; animation: pulse 2s infinite; }

.main-panel {
    display: flex;
    flex: 1;
    gap: 4rem;
}

.library-link {
    writing-mode: vertical-rl;
    text-orientation: upright;
    background: #001100;
    border: 1px solid #0f0;
    color: #0f0;
    padding: 1rem;
    cursor: pointer;
    font-weight: bold;
    letter-spacing: 5px;
    transition: all 0.3s;
    text-align: center;
}
.library-link:hover {
    background: #0f0;
    color: #000;
    box-shadow: 0 0 10px #0f0;
}

.qr-section {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border: 1px solid #333;
    padding: 2rem;
    background: rgba(0,0,0,0.8);
}

.qr-code {
    width: 300px;
    height: 300px;
    border: 5px solid #0f0;
    margin: 1rem 0;
}

.recruitment-log {
    flex: 2;
    border: 1px solid #333;
    padding: 2rem;
    background: rgba(0,0,0,0.8);
    overflow-y: auto;
}

ul { list-style: none; padding: 0; }

.log-entry {
    font-size: 1.5rem;
    padding: 0.5rem;
    border-bottom: 1px solid #111;
    display: flex;
    justify-content: space-between;
}

.VERIFIED { color: #0ff; text-shadow: 0 0 5px #0ff; }
.REJECTED { color: #f00; text-decoration: line-through; }
.SCANNING... { color: #cc0; }

@keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.5; } 100% { opacity: 1; } }
</style>
