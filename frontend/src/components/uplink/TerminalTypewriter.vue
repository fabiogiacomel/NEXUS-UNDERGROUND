<template>
  <div class="terminal-log">
    <div v-for="(line, index) in lines" :key="index" class="log-line">
      <span class="prefix">[SYSTEM]</span> {{ line }}
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, defineEmits } from 'vue'

const props = defineProps({
  logs: { type: Array, required: true },
  speed: { type: Number, default: 600 }
})

const emit = defineEmits(['complete'])
const lines = ref([])

onMounted(() => {
  let i = 0
  const interval = setInterval(() => {
    if (i < props.logs.length) {
      lines.value.push(props.logs[i])
      i++
    } else {
      clearInterval(interval)
      emit('complete')
    }
  }, props.speed)
})
</script>

<style scoped>
.terminal-log {
  font-family: 'VT323', monospace;
  font-size: 1.2rem;
  color: #0f0;
  text-align: left;
  width: 100%;
  max-width: 500px;
}

.log-line {
  margin-bottom: 0.5rem;
  border-bottom: 1px dashed rgba(0, 255, 0, 0.2);
  padding-bottom: 0.2rem;
  animation: fadeIn 0.3s ease-in;
}

.prefix {
  color: #0f0;
  font-weight: bold;
  opacity: 0.7;
  margin-right: 0.5rem;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(5px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
