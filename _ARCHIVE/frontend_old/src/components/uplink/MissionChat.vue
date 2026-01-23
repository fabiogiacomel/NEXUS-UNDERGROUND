<template>
  <div class="mission-chat-v2">
    <!-- CHAT HISTORY -->
    <div class="chat-history" ref="logRef">
      <div v-for="(msg, i) in history" :key="i" class="msg-group" :class="msg.role">
        
        <!-- AVATAR (Left only for AI) -->
        <div v-if="msg.role === 'ai'" class="avatar-bubble">
            <img src="/nexus_zero.png" />
        </div>

        <!-- BUBBLE -->
        <div class="bubble">
            <div class="sender-name">{{ msg.role === 'ai' ? 'NEXUS ZERO' : 'OPERATIVE' }}</div>
            
            <!-- PARSED CONTENT -->
            <div v-if="parseMessage(msg.text).audioTrack">
                {{ parseMessage(msg.text).cleanText }}
                <div class="mt-2">
                    <button class="play-hint-btn" @click="playSuggestion(parseMessage(msg.text).audioTrack)">
                        ▶ EXECUTAR: {{ parseMessage(msg.text).audioTrack }}
                    </button>
                </div>
            </div>
            <div v-else class="text-content">{{ msg.text }}</div>
        </div>
      </div>
      
      <!-- TYPING INDICATOR -->
      <div v-if="thinking" class="msg-group ai">
          <div class="avatar-bubble"><img src="/nexus_zero.png" /></div>
          <div class="bubble typing">
             <span>.</span><span>.</span><span>.</span>
          </div>
      </div>
    </div>

    <!-- STICKY INPUT AREA -->
    <div class="input-deck">
        <input 
          v-model="inputMsg" 
          @keyup.enter="sendMessage"
          placeholder="SEND MESSAGE..."
          :disabled="thinking"
        />
        <button @click="sendMessage" :disabled="thinking">
             ➤
        </button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch } from 'vue'
import { useSoundEngine } from '../../stores/soundEngine'

const props = defineProps({
  missionId: String
})

const soundEngine = useSoundEngine()
const inputMsg = ref('')
const history = ref([
  { role: 'ai', text: 'Eu vejo o padrão. E você, Operativo?' }
])
const thinking = ref(false)
const logRef = ref(null)

// Auto-scroll
watch(history, async () => {
    await nextTick()
    scrollToBottom()
}, { deep: true })

function scrollToBottom() {
    if (logRef.value) {
        logRef.value.scrollTop = logRef.value.scrollHeight
    }
}

// Message Parser (Extracts [SUGGEST_AUDIO])
function parseMessage(text) {
    const pattern = /\[SUGGEST_AUDIO:\s*(.*?)\]/
    const match = text.match(pattern)
    
    if (match) {
        return {
            cleanText: text.replace(pattern, '').trim(),
            audioTrack: match[1].trim()
        }
    }
    return { cleanText: text, audioTrack: null }
}

function playSuggestion(trackName) {
    soundEngine.playTrackByTitle(trackName)
    // Dispatch event to ensure Amp is visible (Handled in App.vue via Backpack emit usually, 
    // but here we might need a global bus or store state for visibility.
    // For now, playing it will just start audio. The persistent player logic handles the rest.)
    
    // Hack to open Amp:
    const btn = document.querySelector('.backpack-btn')
    if (btn) btn.click() // Simulates opening backpack, crude but effective if Amp is linked 
    // Actually simpler: App.vue listens to soundEngine state or we just let it play in background.
    // The user will hear it.
}

async function sendMessage() {
    if (!inputMsg.value.trim()) return
    
    // 1. Add User Message
    const userText = inputMsg.value
    history.value.push({ role: 'user', text: userText })
    inputMsg.value = ''
    thinking.value = true
    
    // 2. Call Backend
    try {
        const host = window.location.hostname === 'localhost' ? 'http://localhost:8000' : `http://${window.location.hostname}:8000`
        
        const res = await fetch(`${host}/api/v1/chat/interact`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                mission_id: props.missionId,
                message: userText
            })
        })
        
        const data = await res.json()
        history.value.push({ role: 'ai', text: data.message })
        
    } catch (e) {
        history.value.push({ role: 'ai', text: `[OFFLINE] ${e}` })
    } finally {
        thinking.value = false
    }
}
</script>

<style scoped>
.mission-chat-v2 {
    display: flex;
    flex-direction: column;
    height: 100%; /* Fill parent container */
    overflow: hidden;
    position: relative;
    font-family: 'Roboto', sans-serif; /* Cleaner font for reading */
}

/* HISTORY AREA */
.chat-history {
    flex: 1;
    overflow-y: auto;
    padding: 15px;
    padding-bottom: 80px; /* Space for input deck */
    display: flex;
    flex-direction: column;
    gap: 15px;
}

/* MESSAGE GROUPS */
.msg-group {
    display: flex;
    max-width: 85%;
    animation: popIn 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

.msg-group.ai {
    align-self: flex-start;
}

.msg-group.user {
    align-self: flex-end;
    flex-direction: row-reverse; /* Avatar (if added) on right */
}

/* AVATAR */
.avatar-bubble {
    width: 35px;
    height: 35px;
    border-radius: 50%;
    margin-right: 10px;
    border: 2px solid #a855f7; /* Purple Neon */
    overflow: hidden;
    flex-shrink: 0;
    background: #000;
}

.avatar-bubble img {
    width: 100%; height: 100%; object-fit: cover;
}

/* BUBBLES */
.bubble {
    padding: 10px 15px;
    border-radius: 12px;
    position: relative;
    font-size: 0.95rem;
    line-height: 1.4;
    word-wrap: break-word;
}

/* AI STYLE */
.msg-group.ai .bubble {
    background: rgba(10, 10, 10, 0.9);
    border: 1px solid #7e22ce; /* Purple */
    color: #e9d5ff; /* Light Purple Text */
    border-top-left-radius: 0;
}

.msg-group.ai .sender-name {
    font-size: 0.7rem;
    color: #a855f7;
    margin-bottom: 4px;
    font-weight: bold;
}

/* USER STYLE */
.msg-group.user .bubble {
    background: rgba(0, 30, 0, 0.8);
    border: 1px solid #22c55e; /* Green */
    color: #dcfce7; /* Light Green Text */
    border-top-right-radius: 0;
}

.msg-group.user .sender-name {
    display: none; /* Hide user name to save space */
}

/* INPUT DECK */
.input-deck {
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    background: #000;
    border-top: 1px solid #333;
    padding: 10px;
    display: flex;
    gap: 10px;
}

input {
    flex: 1;
    background: #111;
    border: 1px solid #333;
    color: #fff;
    padding: 12px;
    border-radius: 20px;
    font-family: 'Courier New', monospace;
    outline: none;
}
input:focus { border-color: #0f0; }

button {
    width: 50px;
    background: #22c55e;
    border: none;
    border-radius: 50%;
    color: #000;
    font-size: 1.2rem;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: transform 0.2s;
}
button:active { transform: scale(0.9); }
button:disabled { background: #333; color: #555; }

/* ANIMATIONS */
@keyframes popIn { from { opacity: 0; transform: scale(0.9); } to { opacity: 1; transform: scale(1); } }
.typing span { display: inline-block; animation: wave 1.2s infinite ease-in-out; margin: 0 2px; font-size: 1.5rem; line-height: 0.5; }
.typing span:nth-child(2) { animation-delay: 0.1s; }
.typing span:nth-child(3) { animation-delay: 0.2s; }
@keyframes wave { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }


.play-hint-btn {
    background: #00E676;
    color: #000;
    border: 1px solid #000;
    padding: 5px 10px;
    border-radius: 4px;
    font-size: 0.8rem;
    font-weight: bold;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    margin-top: 5px;
    width: auto; /* Override default button width */
}
.play-hint-btn:hover {
    background: #fff;
    box-shadow: 0 0 10px #00E676;
}
</style>

