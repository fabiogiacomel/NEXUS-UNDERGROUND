<template>
  <div class="nexus-root-container">
    <!-- Mode: Terminal -->
    <div v-show="mode === 'TERMINAL'" class="mode-layer terminal-layer">
      <Terminal ref="terminalRef" @command="handleCommand" />
    </div>

    <!-- Mode: Story Editor (Root) -->
    <transition name="glitch-fade">
      <div v-show="mode === 'STORY_EDITOR'" class="mode-layer editor-layer">
        <StoryEditor />
        <!-- Floating Terminal Toggle -->
        <div class="terminal-toggle" @click="toggleMode">
            <span class="material-icons">terminal</span> _terminal
        </div>
      </div>
    </transition>
    
    <!-- Transition Overlay -->
    <div v-if="isTransitioning" class="glitch-overlay"></div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Terminal from '../components/Terminal.vue'
import StoryEditor from '../components/root/StoryEditor.vue'

const mode = ref('TERMINAL') // TERMINAL | STORY_EDITOR
const isTransitioning = ref(false)

const handleCommand = (cmd) => {
    // Check for specific activation command
    if (cmd.trim() === 'nexus_root' || cmd.trim() === 'sudo su root') {
        triggerTransformation()
    }
}

const triggerTransformation = () => {
    isTransitioning.value = true
    
    // Play sound?
    
    setTimeout(() => {
        mode.value = 'STORY_EDITOR'
        isTransitioning.value = false
    }, 1500) // 1.5s glitch effect
}

const toggleMode = () => {
    // Quick toggle back to terminal to run commands
    if (mode.value === 'STORY_EDITOR') {
        mode.value = 'TERMINAL'
    } else {
        mode.value = 'STORY_EDITOR'
    }
}
</script>

<style scoped>
.nexus-root-container {
    width: 100vw;
    height: 100vh;
    background: #000;
    overflow: hidden;
    position: relative;
}

.mode-layer {
    width: 100%;
    height: 100%;
    position: absolute;
    top: 0;
    left: 0;
}

.terminal-layer {
    z-index: 10;
}

.editor-layer {
    z-index: 20;
}

/* Glitch Transition */
.glitch-fade-enter-active,
.glitch-fade-leave-active {
  transition: opacity 0.2s ease;
}

.glitch-fade-enter-from,
.glitch-fade-leave-to {
  opacity: 0;
}

.glitch-overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    background: #00ff41;
    z-index: 999;
    opacity: 0;
    animation: glitch-anim 1.5s steps(10) forwards;
    pointer-events: none;
}

@keyframes glitch-anim {
    0% { opacity: 0; clip-path: inset(50% 0 50% 0); }
    10% { opacity: 1; clip-path: inset(10% 0 80% 0); background-color: #fff; }
    20% { opacity: 0.5; clip-path: inset(80% 0 5% 0); background-color: #ff0055; }
    30% { opacity: 1; clip-path: inset(40% 0 40% 0); background-color: #00ff41; }
    50% { opacity: 0; transform: scale(1.1); }
    100% { opacity: 0; }
}

.terminal-toggle {
    position: absolute;
    bottom: 20px;
    right: 20px;
    background: #000;
    border: 1px solid #333;
    padding: 10px;
    cursor: pointer;
    color: #666;
    font-family: monospace;
    z-index: 100;
}

.terminal-toggle:hover {
    color: #00ff41;
    border-color: #00ff41;
}
</style>
