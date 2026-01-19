<template>
  <div class="story-map-container">
    <VueFlow 
      v-model="elements" 
      :fit-view-on-init="true"
      class="basicflow"
      @node-click="onNodeClick"
      @node-drag-stop="onNodeDragStop"
    >
      <Background pattern-color="#333" :gap="20" />
      <Controls />
      
      <template #node-custom="props">
         <div :class="['custom-node', props.data.status.toLowerCase()]">
             <div class="node-header">{{ props.data.label }}</div>
             <div v-if="props.data.population > 0" class="population-badge">
                {{ props.data.population }} 👤
             </div>
             <div class="status-indicator">{{ props.data.status }}</div>
         </div>
      </template>
    </VueFlow>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { VueFlow, useVueFlow } from '@vue-flow/core'
import { Background } from '@vue-flow/background'
import { Controls } from '@vue-flow/controls'
import '@vue-flow/core/dist/style.css'
import '@vue-flow/core/dist/theme-default.css'
import '@vue-flow/controls/dist/style.css'

const props = defineProps(['initialNodes', 'initialEdges'])
const emit = defineEmits(['node-update', 'node-moved'])

const elements = ref([])

onMounted(() => {
    // Initial Load - Typically passed from parent, but simplified here
})

// Expose refresh method
function refresh(nodes, edges) {
    elements.value = [...nodes, ...edges]
}

function onNodeDragStop(e) {
    // e.node contains the updated position
    emit('node-moved', { 
        id: e.node.id, 
        position: e.node.position 
    })
}

function onNodeClick(e) {
    const node = e.node
    if (node.data.status === 'LOCKED') {
        const confirmUnlock = confirm(`Unlock Mission: ${node.data.label}?`)
        if (confirmUnlock) {
            emit('node-update', { id: node.id, status: 'ACTIVE' })
        }
    }
}

defineExpose({ refresh })
</script>

<style scoped>
.story-map-container {
  width: 100%;
  height: 100%;
  background: #050505;
  border: 1px solid #111;
}

.custom-node {
  background: #111;
  border: 1px solid #333;
  padding: 10px;
  border-radius: 4px;
  min-width: 150px;
  text-align: center;
  color: #fff;
  font-family: 'Courier New', monospace;
  position: relative;
  transition: all 0.3s;
}

.custom-node.active { border-color: #0f0; box-shadow: 0 0 10px rgba(0,255,0,0.2); }
.custom-node.completed { border-color: #0af; opacity: 0.7; }
.custom-node.locked { border-color: #555; opacity: 0.5; border-style: dashed; }

.node-header { font-weight: bold; margin-bottom: 5px; }
.population-badge {
    position: absolute;
    top: -10px;
    right: -10px;
    background: #f00;
    color: #fff;
    border-radius: 50%;
    width: 24px;
    height: 24px;
    font-size: 0.8rem;
    display: flex;
    justify-content: center;
    align-items: center;
}
</style>
