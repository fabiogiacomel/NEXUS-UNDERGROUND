<template>
  <div class="live-log">
    <div v-for="log in logs" :key="log.id" :class="['log-item', log.type.toLowerCase()]">
      <span class="timestamp">{{ formatTime(log.timestamp) }}</span>
      <span class="message">{{ log.message }}</span>
    </div>
  </div>
</template>

<script setup>
defineProps(['logs'])

function formatTime(iso) {
  const d = new Date(iso)
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}
</script>

<style scoped>
.live-log {
  background: #111;
  border: 1px solid #333;
  height: 200px;
  overflow-y: auto;
  padding: 10px;
  font-family: 'Courier New', monospace;
  font-size: 0.85rem;
}

.log-item {
  margin-bottom: 5px;
  border-bottom: 1px solid #222;
  padding-bottom: 2px;
}

.timestamp {
  color: #666;
  margin-right: 8px;
}

.critical { color: #f55; }
.info { color: #0f0; }
</style>
