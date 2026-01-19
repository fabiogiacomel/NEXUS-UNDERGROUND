<template>
  <div 
    ref="backpackRef"
    class="ghost-backpack"
    :class="{ 'is-open': isOpen }"
    :style="style"
  >
    <!-- Main FAB -->
    <v-btn
      icon
      size="x-large"
      color="black"
      class="backpack-btn"
      elevation="10"
      @click="toggleInventory"
    >
      <v-icon size="32" color="primary">mdi-bag-personal</v-icon>
    </v-btn>

    <!-- Inventory Grid (Expands when open) -->
    <div v-if="isOpen" class="inventory-grid">
        <div class="inventory-item" @click="openNotebook">
            <v-icon color="secondary" size="large">mdi-laptop</v-icon>
            <span class="text-caption">Notebook</span>
        </div>
        <div class="inventory-item disabled">
            <v-icon color="grey" size="large">mdi-tools</v-icon>
            <span class="text-caption">Tools</span>
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useDraggable } from '@vueuse/core'

const backpackRef = ref(null)
const isOpen = ref(false)

// Draggable logic
// Initial position: Bottom Right
const { style } = useDraggable(backpackRef, {
  initialValue: { x: window.innerWidth - 100, y: window.innerHeight - 100 },
  preventDefault: true
})

const toggleInventory = () => {
    isOpen.value = !isOpen.value
}

// Emits event to open Nexus Amp
const emit = defineEmits(['open-amp'])

const openNotebook = () => {
    emit('open-amp')
    isOpen.value = false // Auto close after selection
}
</script>

<style scoped>
.ghost-backpack {
    position: fixed;
    z-index: 9990;
    cursor: move;
    display: flex;
    flex-direction: column-reverse; /* Items appear above btn */
    align-items: center;
    gap: 10px;
}

.backpack-btn {
    border: 2px solid #00E676; /* Hacker Green (Primary) */
    box-shadow: 0 0 15px rgba(0, 230, 118, 0.4);
}

.inventory-grid {
    background: rgba(0,0,0,0.9);
    border: 1px solid #333;
    border-radius: 12px;
    padding: 10px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    backdrop-filter: blur(5px);
    margin-bottom: 10px;
}

.inventory-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 10px;
    border: 1px solid #333;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
    width: 80px;
    height: 80px;
}

.inventory-item:hover {
    background: rgba(255, 255, 255, 0.1);
    border-color: #00E676;
}

.inventory-item.disabled {
    opacity: 0.5;
    cursor: not-allowed;
    border-color: transparent;
}
</style>
