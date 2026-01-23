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
  backdrop-filter: blur(4px);
  display: flex;
  justify-content: center;
  align-items: flex-end; /* Mobile: Bottom Sheet */
  z-index: 100;
  padding: var(--space-4);
}

.gavel-modal {
  background: var(--color-surface);
  width: 100%;
  padding: var(--space-4);
  border-top: 4px solid var(--color-danger);
  border-radius: var(--border-radius) var(--border-radius) 0 0;
  color: var(--color-text-primary);
  font-family: var(--font-heading);
  box-shadow: 0 -10px 40px rgba(0,0,0,0.5);
}

h2 { 
    text-transform: uppercase; 
    color: var(--color-danger); 
    margin-bottom: var(--space-4);
    font-size: var(--font-xl);
    border-bottom: 1px solid var(--border-color);
    padding-bottom: var(--space-2);
}

.current-stats {
    display: flex;
    justify-content: space-between;
    margin-bottom: var(--space-4);
    font-family: var(--font-body);
    color: var(--color-text-secondary);
}

.actions { display: flex; flex-direction: column; gap: var(--space-2); margin-bottom: var(--space-4); }

.btn {
  padding: var(--space-3);
  font-size: var(--font-base);
  font-family: inherit;
  font-weight: bold;
  border: 1px solid transparent;
  cursor: pointer;
  color: #fff;
  text-transform: uppercase;
  letter-spacing: 1px;
  transition: all var(--transition-fast);
}
.btn:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.3); }

.reward { background: #004400; border-color: var(--color-accent); }
.punish { background: #442200; border-color: var(--color-warning); }
.prison { background: #440000; border-color: var(--color-danger); animation: pulse 2s infinite; }
.restore { background: #000044; border-color: var(--color-info); }
.cancel { background: transparent; border-color: var(--color-text-muted); color: var(--color-text-muted); }

@keyframes pulse { 50% { opacity: 0.8; } }

/* === DESKTOP: CENTERED MODAL === */
@media (min-width: 768px) {
    .modal-overlay {
        align-items: center; /* Center vertically */
    }

    .gavel-modal {
        max-width: 500px;
        border-radius: var(--border-radius);
        border: 1px solid var(--border-color);
        border-top: 4px solid var(--color-danger); /* Keep accent */
    }
}
</style>
