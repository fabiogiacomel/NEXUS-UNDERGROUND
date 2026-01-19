<template>
  <div v-if="operative" class="modal-overlay" @click.self="$emit('close')">
    <div class="gavel-modal">
      <h2>JULGAMENTO: {{ operative.nickname }}</h2>
      
      <div class="current-stats">
        <p>Karma: {{ operative.karma }}</p>
        <p>Status: {{ operative.status }}</p>
      </div>

      <div class="actions">
        <button class="btn reward" @click="emitJudgement('KARMA_BOOST')">
          +10 KARMA (Recompensa)
        </button>
        
        <button class="btn punish" @click="emitJudgement('KARMA_PENALTY')">
          -10 KARMA (Punição)
        </button>
        
        <button class="btn prison" @click="emitJudgement('REDEMPTION')">
          🚨 REDEMPTION PROC (Banir)
        </button>
        
        <button v-if="operative.status === 'REDEMPTION'" class="btn restore" @click="emitJudgement('RESTORE')">
          🧬 RESTORE ACCESS
        </button>
      </div>
      
      <button class="btn cancel" @click="$emit('close')">CANCELAR</button>
    </div>
  </div>
</template>

<script setup>
const props = defineProps(['operative'])
const emit = defineEmits(['close', 'judge'])

function emitJudgement(action) {
  emit('judge', { opId: props.operative.id, action })
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0; left: 0; width: 100%; height: 100%;
  background: rgba(0,0,0,0.8);
  display: flex;
  justify-content: center;
  align-items: flex-end; /* Bottom sheet logic */
  z-index: 100;
}

.gavel-modal {
  background: #222;
  width: 100%;
  padding: 20px;
  border-top: 2px solid #f00;
  border-radius: 10px 10px 0 0;
  color: #fff;
  font-family: 'Courier New', monospace;
}

h2 { text-transform: uppercase; color: #f00; margin-bottom: 20px; }

.actions { display: flex; flex-direction: column; gap: 10px; margin-bottom: 20px; }

.btn {
  padding: 15px;
  font-size: 1rem;
  font-family: inherit;
  font-weight: bold;
  border: none;
  cursor: pointer;
  color: #fff;
}

.reward { background: #004400; border: 1px solid #0f0; }
.punish { background: #442200; border: 1px solid #fa0; }
.prison { background: #440000; border: 1px solid #f00; animation: pulse 2s infinite; }
.restore { background: #000044; border: 1px solid #0af; }
.cancel { background: transparent; border: 1px solid #666; color: #aaa; }

@keyframes pulse { 50% { opacity: 0.8; } }
</style>
