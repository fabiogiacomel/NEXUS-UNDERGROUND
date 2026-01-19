<template>
  <div 
    v-if="visible" 
    class="tactical-overlay"
    :style="{ top: `${top}px`, left: `${left}px` }"
    @mousedown="startDrag"
  >
    <!-- Header / Handle -->
    <div class="overlay-header d-flex align-center justify-space-between px-2 py-1">
      <div class="text-caption text-uppercase text-error font-weight-bold tracking-wider">
        <v-icon size="small" color="error" class="mr-1">mdi-record</v-icon>
        Live Feed
      </div>
      <v-btn 
        icon="mdi-close" 
        variant="text" 
        density="compact" 
        color="error" 
        size="small"
        @click="terminateFeed"
        title="TERMINATE FEED"
      ></v-btn>
    </div>

    <!-- Video Container -->
     <div class="video-container">
        <video 
            ref="videoPlayer"
            :src="videoSrc"
            autoplay 
            controls 
            class="fill-width"
            @ended="onVideoEnded"
        ></video>
     </div>
     
     <!-- Status Bar -->
     <div class="overlay-footer px-2 py-1 text-caption text-grey">
        STATUS: ENCRYPTED // PROTOCOL: GHOST
     </div>
  </div>
</template>

<script setup>
import { ref, watch, onUnmounted } from 'vue'

// Logic for dragging
const visible = ref(false)
const videoSrc = ref('')
const top = ref(100)
const left = ref(window.innerWidth - 340) // Default to right side
const isDragging = ref(false)
const dragOffset = ref({ x: 0, y: 0 })

// Expose API to other components (via event bus or store, but for now we can use a global event or simply listen to props if integrated that way. 
// However, the request implies this is a global singleton. We'll use a simple event bus pattern or just expose methods if using template refs, 
// strictly speaking Pinia is better but for visual transient state, local is fine.
// actually, let's use a browser custom event for simplicity of triggering from anywhere 'nexus-video-feed')

const startDrag = (e) => {
    // Only drag from header
    if (!e.target.closest('.overlay-header')) return;
    
    isDragging.value = true
    dragOffset.value = {
        x: e.clientX - left.value,
        y: e.clientY - top.value
    }
    window.addEventListener('mousemove', onDrag)
    window.addEventListener('mouseup', stopDrag)
}

const onDrag = (e) => {
    if (!isDragging.value) return
    top.value = e.clientY - dragOffset.value.y
    left.value = e.clientX - dragOffset.value.x
}

const stopDrag = () => {
    isDragging.value = false
    window.removeEventListener('mousemove', onDrag)
    window.removeEventListener('mouseup', stopDrag)
}

const terminateFeed = () => {
    visible.value = false
    videoSrc.value = ''
}

const onVideoEnded = () => {
    // Optional: auto-close or loop
    // visible.value = false
}

// Global Event Listener for simplicity in this prototype
// Usage: window.dispatchEvent(new CustomEvent('nexus-video-feed', { detail: { src: '/media/video/intro.mp4' } }))
const handleVideoEvent = (e) => {
    const src = e.detail?.src
    if (src) {
        videoSrc.value = src
        visible.value = true
        // Reset position if off-screen (basic check)
        if (left.value > window.innerWidth) left.value = window.innerWidth - 340
    }
}

window.addEventListener('nexus-video-feed', handleVideoEvent)

onUnmounted(() => {
    window.removeEventListener('nexus-video-feed', handleVideoEvent)
    window.removeEventListener('mousemove', onDrag)
    window.removeEventListener('mouseup', stopDrag)
})
</script>

<style scoped>
.tactical-overlay {
    position: fixed;
    width: 320px;
    background: rgba(10, 10, 15, 0.95);
    border: 1px solid #ff0055; /* Cyberpunk Red */
    border-radius: 4px;
    box-shadow: 0 0 20px rgba(255, 0, 85, 0.2);
    z-index: 9999;
    backdrop-filter: blur(5px);
    overflow: hidden;
    user-select: none;
}

.overlay-header {
    background: rgba(255, 0, 85, 0.1);
    border-bottom: 1px solid rgba(255, 0, 85, 0.3);
    cursor: grab;
}

.overlay-header:active {
    cursor: grabbing;
}

.video-container {
    background: #000;
    aspect-ratio: 16/9;
    display: flex;
    align-items: center;
    justify-content: center;
}

video {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.overlay-footer {
    font-size: 0.6rem !important;
    background: rgba(0,0,0,0.8);
    letter-spacing: 1px;
}
</style>
