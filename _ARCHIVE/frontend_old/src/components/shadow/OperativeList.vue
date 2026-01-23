<template>
  <div class="roster">
    <div 
      v-for="op in operatives" 
      :key="op.id" 
      class="op-card"
      @click="$emit('select', op)"
    >
      <div class="op-header">
        <span class="nickname">{{ op.nickname }}</span>
        <span 
          class="status-badge" 
          :class="op.status.toLowerCase()"
        >{{ op.status }}</span>
      </div>
      
      <div class="karma-container">
        <div class="karma-bar">
          <div 
            class="karma-fill" 
            :style="{ width: op.karma + '%', backgroundColor: getKarmaColor(op.karma) }"
          ></div>
        </div>
        <span class="karma-value" :style="{ color: getKarmaColor(op.karma) }">{{ op.karma }}%</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps(['operatives'])

function getKarmaColor(k) {
  if (k < 30) return 'var(--color-danger)'
  if (k < 50) return 'var(--color-warning)'
  return 'var(--color-accent)'
}
</script>

<style scoped>
.roster {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.op-card {
  background: var(--color-surface);
  border: 1px solid var(--border-color);
  padding: var(--space-3);
  border-radius: var(--border-radius);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.op-card:hover {
  background: var(--color-surface-hover);
  border-color: var(--color-accent-dim);
  transform: translateX(4px);
}

.op-card:active { background: #333; }

.op-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: var(--space-2);
  color: var(--color-text-primary);
  font-family: var(--font-body);
  font-weight: bold;
}

.status-badge {
  font-size: var(--font-xs);
  padding: 2px 6px;
  border-radius: 2px;
  text-transform: uppercase;
}
.status-badge.active { background: #003300; color: var(--color-accent); border: 1px solid var(--color-accent-dim); }
.status-badge.redemption { background: #330000; color: var(--color-danger); border: 1px solid var(--color-danger); }
.status-badge.offline { color: var(--color-text-muted); border: 1px solid var(--color-text-muted); }

.karma-container {
    display: flex;
    align-items: center;
    gap: var(--space-2);
}

.karma-bar {
  background: var(--color-bg);
  height: 6px;
  flex: 1;
  border-radius: 3px;
  overflow: hidden;
}
.karma-fill { height: 100%; transition: width 0.5s; }

.karma-value {
    font-size: var(--font-xs);
    font-family: var(--font-heading);
    font-weight: bold;
    min-width: 3ch;
    text-align: right;
}
</style>
