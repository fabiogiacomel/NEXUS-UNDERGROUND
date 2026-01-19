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
        <span :class="['status-badge', op.status.toLowerCase()]">{{ op.status }}</span>
      </div>
      
      <div class="karma-bar">
        <div 
          class="karma-fill" 
          :style="{ width: op.karma + '%', backgroundColor: getKarmaColor(op.karma) }"
        ></div>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps(['operatives'])

function getKarmaColor(k) {
  if (k < 30) return '#f00'    // Critical
  if (k < 50) return '#fa0'    // Warning
  return '#0f0'                // Good
}
</script>

<style scoped>
.roster {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.op-card {
  background: #1a1a1a;
  border: 1px solid #333;
  padding: 15px;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.2s;
}

.op-card:active { background: #333; }

.op-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  color: #fff;
  font-family: 'Courier New', monospace;
  font-weight: bold;
}

.status-badge {
  font-size: 0.7rem;
  padding: 2px 6px;
  border-radius: 2px;
}
.status-badge.active { background: #003300; color: #0f0; }
.status-badge.redemption { background: #330000; color: #f55; }

.karma-bar {
  background: #333;
  height: 6px;
  width: 100%;
}
.karma-fill { height: 100%; transition: width 0.5s; }
</style>
