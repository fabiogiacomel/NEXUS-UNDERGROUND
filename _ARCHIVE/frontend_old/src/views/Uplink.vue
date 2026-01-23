<template>
  <div class="uplink-orchestrator" :class="{ 'reduced-motion': reducedMotion }">
    <!-- Background Effects -->
    <div v-if="!reducedMotion" class="scanline"></div>
    <div class="crt-overlay"></div>
    <div class="matrix-bg"></div>

    <div class="content-frame">
      <!-- UX: Progress Header -->
      <div v-if="currentStep > 0 && currentAct !== 'GRANTED'" class="progress-indicator">
        <span class="step-label">UPLINK SEQUENCE</span>
        <div class="step-track">
          <div 
            class="step-fill" 
            :style="{ width: `${(currentStep / totalSteps) * 100}%` }"
          ></div>
        </div>
        <span class="step-count">STEP {{ currentStep }}/{{ totalSteps }}</span>
      </div>

      <!-- ACT 1: BOOT (Terminal) -->
      <div v-if="currentAct === 'BOOT'" class="act-boot full-width">
        <TerminalTypewriter 
          :logs="bootPayload" 
          :speed="reducedMotion ? 50 : 500" 
          @complete="nextAct('CHOICE')"
        />
      </div>

      <!-- ACT 2: CHOICE (Pills) -->
      <div v-if="currentAct === 'CHOICE'" class="act-choice">
        <GlitchText 
          text="ACORDE." 
          subtext="O sistema está te observando." 
          :disableGlitch="reducedMotion"
        />
        
        <div class="pills-row">
          <ChoicePill 
            variant="blue" 
            title="PÍLULA AZUL" 
            description="Ignorância é uma bênção."
            @select="makeChoice('BLUE')"
          />
          <ChoicePill 
            variant="red" 
            title="PÍLULA VERMELHA" 
            description="Descubra a verdade."
            @select="makeChoice('RED')"
          />
        </div>
      </div>

      <!-- ACT 3: IDENTITY (Register) -->
      <div v-if="currentAct === 'IDENTITY'" class="act-identity">
        <GlitchText text="QUEM É VOCÊ?" :disableGlitch="reducedMotion" />
        <p class="instruction">Digite seu codinome para o registro.</p>
        
        <TuiInput 
          v-model="inputData.nickname"
          placeholder="CODINOME"
          submitLabel="INICIAR UPLINK"
          :error="errors.identity"
          @submit="submitIdentity"
        />
      </div>

      <!-- ACT 4: RECRUITMENT (Game) -->
      <div v-if="currentAct === 'GAME'" class="act-game">
        <GlitchText 
          text="PROVA DE ATENÇÃO" 
          subtext="O padrão aparecerá no ruído." 
          :disableGlitch="reducedMotion"
        />
        
        <div class="noise-display" :class="{ 'static-noise': reducedMotion }">
          {{ noiseText }}
          <span v-if="showTarget" class="target-word" :class="{ 'glitch-effect': !reducedMotion }">NEXUS</span>
        </div>

        <TuiInput 
          v-model="inputData.gameCode"
          placeholder="SENHA"
          submitLabel="VERIFICAR"
          :error="errors.game"
          :autoFocus="true"
          @submit="submitGame"
        />
      </div>

      <!-- ACT 5: SUCCESS -->
      <div v-if="currentAct === 'GRANTED'" class="act-success">
         <GlitchText text="ACESSO CONCEDIDO" :disableGlitch="reducedMotion" />
         <TerminalTypewriter 
            :logs="['Carregando Dashboard...', 'Bem-vindo ao Submundo.']" 
            :speed="reducedMotion ? 50 : 300"
         />
      </div>

    </div>

    <!-- UX: Accuracy/Accessibility Tools -->
    <div class="accessibility-controls">
      <label class="toggle-control">
        <input type="checkbox" v-model="reducedMotion">
        <span class="toggle-label">REDUCE MOTION</span>
      </label>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
// Atomic Components
import TerminalTypewriter from '../components/uplink/TerminalTypewriter.vue'
import ChoicePill from '../components/uplink/ChoicePill.vue'
import TuiInput from '../components/uplink/TuiInput.vue'
import GlitchText from '../components/uplink/GlitchText.vue'

const router = useRouter()
const currentAct = ref('BOOT')
const errors = ref({ identity: '', game: '' })
const inputData = ref({ nickname: '', gameCode: '' })
const sessionId = ref('')
const reducedMotion = ref(false)

// Step Logic
const stepsOrder = ['BOOT', 'CHOICE', 'IDENTITY', 'GAME', 'GRANTED']
const totalSteps = 4 // Excludes GRANTED
const currentStep = computed(() => {
  const  idx = stepsOrder.indexOf(currentAct.value)
  return idx >= 4 ? 4 : idx + 1
})

// CONFIGURATION (PT-BR)
const bootPayload = [
  "INICIANDO KERNEL...",
  "CARREGANDO DRIVERS NEURAIS...",
  "BURLANDO FIREWALL CORPORATIVO...",
  "CONEXÃO ESTABELECIDA."
]

// API UTILS (Dynamic Host)
const API_HOST = `http://${window.location.hostname}:8000`

onMounted(async () => {
  // Check OS settings for motion
  const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
  if (mediaQuery.matches) reducedMotion.value = true

  // Session Management (Device Fingerprint)
  let stored = localStorage.getItem('nexus_sid');
  if (!stored) {
    stored = 'sess_' + Math.random().toString(36).substr(2, 9);
    localStorage.setItem('nexus_sid', stored);
  }
  sessionId.value = stored;

  // Auto-Login Check (User Credentials)
  const cachedCreds = localStorage.getItem('nexus_creds');
  if (cachedCreds) {
      try {
          const creds = JSON.parse(cachedCreds);
          const res = await fetch(`${API_HOST}/api/v1/auth/restore`, {
              method: 'POST',
              headers: {'Content-Type': 'application/json'},
              body: JSON.stringify(creds)
          });
          
          if (res.ok) {
              console.log("Session Restored. Skipping Intro.");
              // Skip to Success
              currentAct.value = 'GRANTED';
              const data = await res.json();
              // Redirect
              setTimeout(() => router.push('/dashboard'), 1500);
          }
      } catch (e) {
          console.warn("Auto-login failed:", e);
          localStorage.removeItem('nexus_creds'); // Clear invalid cache
      }
  }
})

function nextAct(actName) {
  setTimeout(() => {
    currentAct.value = actName
  }, reducedMotion.value ? 0 : 1000)
}

// --- LOGIC: CHOICE ---
async function makeChoice(color) {
  try {
     const res = await fetch(`${API_HOST}/api/v1/auth/choice`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ choice: color, session_id: sessionId.value })
     })
     const data = await res.json()
     
     if (color === 'BLUE') {
        window.location.href = "https://google.com" // Blue Pill Exit
     } else {
        nextAct('IDENTITY')
     }
  } catch (e) {
    console.error("Backend offline, forcing progression for debug")
    nextAct('IDENTITY')
  }
}

// --- LOGIC: IDENTITY ---
async function submitIdentity() {
  if (inputData.value.nickname.length < 3) {
    errors.value.identity = "Codinome muito curto."
    return
  }
  
  try {
    const res = await fetch(`${API_HOST}/api/v1/auth/register?nickname=${inputData.value.nickname}&mac_address=${sessionId.value}`, {
       method: 'POST'
    })
    
    if (res.ok) {
        const data = await res.json();
        // Save Credentials for Auto-Login
        localStorage.setItem('nexus_creds', JSON.stringify({
            operative_id: data.operative_id,
            nickname: data.nickname
        }));
        
        initGame()
        nextAct('GAME')
    } else {
        const errText = await res.text()
        console.error("Register Error:", res.status, errText)
        errors.value.identity = `Erro ${res.status}: ${errText.substring(0, 50)}`
    }
  } catch (e) {
    console.error(e)
    alert(`FAIL: ${API_HOST}\n${e.message}`)
    errors.value.identity = `Erro: ${e.message}`
  }
}

// --- LOGIC: GAME ---
const noiseText = ref('')
const showTarget = ref(false)
let noiseInterval, targetInterval

function initGame() {
  noiseInterval = setInterval(() => {
    noiseText.value = Math.random().toString(36).substring(2, 10).toUpperCase()
  }, reducedMotion.value ? 500 : 100) // Slower update if reduced motion
  
  targetInterval = setInterval(() => {
    showTarget.value = true
    setTimeout(() => showTarget.value = false, 600)
  }, 3000)
}

async function submitGame() {
    try {
        const res = await fetch(`${API_HOST}/api/v1/auth/verify`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ input: inputData.value.gameCode, session_id: sessionId.value })
        })
        const data = await res.json()
        
        if (data.status === 'GRANTED') {
            clearInterval(noiseInterval)
            clearInterval(targetInterval)
            nextAct('GRANTED')
            
            // Dynamic Redirect from Backend
            const target = data.redirect || '/dashboard'
            setTimeout(() => router.push(target), 2000)
        } else {
            errors.value.game = "Senha Incorreta."
            inputData.value.gameCode = ''
        }
    } catch(e) {
         // Fallback local validation
         if (inputData.value.gameCode.toUpperCase() === 'NEXUS') {
            nextAct('GRANTED')
            setTimeout(() => router.push('/dashboard'), 2500)
         } else {
            errors.value.game = "Senha Incorreta (Offline Mode)."
         }
    }
}

onUnmounted(() => {
    clearInterval(noiseInterval)
    clearInterval(targetInterval)
})

</script>

<style scoped>
.uplink-orchestrator {
  background-color: var(--color-bg);
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-4);
  position: relative;
  overflow: hidden;
  color: var(--color-accent);
}

.content-frame {
  z-index: 10;
  width: 100%;
  max-width: 700px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.full-width {
    width: 100%;
}

/* UX: Progress */
.progress-indicator {
    width: 100%;
    margin-bottom: var(--space-6);
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
}

.step-label {
    font-size: var(--font-xs);
    font-family: var(--font-heading);
    letter-spacing: 0.1em;
    color: var(--color-text-muted);
}

.step-track {
    width: 100%;
    height: 4px;
    background: var(--color-surface);
    border: 1px solid var(--border-color);
    position: relative;
}

.step-fill {
    height: 100%;
    background: var(--color-accent);
    box-shadow: 0 0 10px var(--color-accent-glow);
    transition: width 0.5s ease-in-out;
}

.step-count {
    font-size: var(--font-xs);
    align-self: flex-end;
    color: var(--color-text-muted);
}


/* COMPONENT LAYOUTS */
.pills-row {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  width: 100%;
  margin-top: var(--space-4);
}
@media (min-width: 600px) {
  .pills-row { flex-direction: row; }
}

.instruction {
  font-family: var(--font-body);
  margin-bottom: var(--space-4);
  opacity: 0.8;
  color: var(--color-text-secondary);
}

/* GAME VISUALS */
.noise-display {
  font-family: var(--font-heading);
  font-size: 3rem;
  margin: 30px 0;
  min-height: 60px;
  position: relative;
  border: 1px dashed var(--color-accent-dim);
  width: 100%;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0,0,0,0.3);
}

.target-word {
  position: absolute;
  background: var(--color-bg);
  padding: 0 10px;
  color: var(--color-text-primary);
  font-weight: bold;
  border: 1px solid var(--color-accent);
}

.glitch-effect {
  animation: glitch 0.5s infinite;
}

/* BACKGROUND EFFECTS */
.scanline {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 2px;
  background: rgba(0, 255, 0, 0.1);
  animation: scan 6s linear infinite;
  pointer-events: none;
}
@keyframes scan { 0% { top: 0%; } 100% { top: 100%; } }

.crt-overlay {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 100%;
  background: radial-gradient(circle, transparent 60%, rgba(0,0,0,0.8) 100%);
  pointer-events: none;
  z-index: 5;
}

/* Accessibility */
.accessibility-controls {
    position: absolute;
    bottom: var(--space-4);
    right: var(--space-4);
    z-index: 20;
    opacity: 0.6;
}
.accessibility-controls:hover { opacity: 1; }

.toggle-control {
    display: flex;
    gap: var(--space-2);
    align-items: center;
    cursor: pointer;
    font-size: var(--font-xs);
    font-family: var(--font-heading);
    color: var(--color-text-muted);
}

</style>
