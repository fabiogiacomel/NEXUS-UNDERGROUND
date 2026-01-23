<template>
  <div 
    v-if="visible"
    ref="ampRef"
    class="nexus-amp"
    :style="style"
  >
    <!-- Header -->
    <div class="amp-header d-flex justify-space-between align-center">
        <div class="d-flex align-center">
            <v-icon size="small" color="secondary" class="mr-2">mdi-music-circle</v-icon>
            <span class="text-caption font-weight-bold">NEXUS AMP v2.0</span>
        </div>
        <v-btn icon="mdi-close" size="x-small" variant="text" color="grey" @click="$emit('close')"></v-btn>
    </div>

    <!-- Visualization (Fake Bars + Info) -->
    <div class="amp-display my-2 pa-2">
        <div class="track-info mb-2 text-center">
            <div class="text-subtitle-2 text-truncate text-secondary font-weight-bold">
                {{ currentTrack?.title || 'NO DISC' }}
            </div>
            <div class="text-caption text-grey">
                {{ currentTrack?.genre || 'INSERT DISK' }}
            </div>
        </div>

        <!-- Visualizer Bars -->
        <div class="visualizer d-flex justify-center align-end" :class="{ 'active': isPlaying }">
            <div class="bar" style="height: 40%"></div>
            <div class="bar" style="height: 70%"></div>
            <div class="bar" style="height: 30%"></div>
            <div class="bar" style="height: 90%"></div>
            <div class="bar" style="height: 50%"></div>
            <div class="bar" style="height: 80%"></div>
            <div class="bar" style="height: 20%"></div>
        </div>
    </div>

    <!-- Hint Context Scroller (Marquee style if needed, detailed block for now) -->
    <div v-if="currentTrack?.hint_context" class="hint-ticker px-2 py-1 mb-2 text-caption text-warning bg-grey-darken-4 text-center">
        <v-icon size="small" color="warning">mdi-lock-open</v-icon> {{ currentTrack.hint_context }}
    </div>

    <!-- Controls -->
    <div class="amp-controls d-flex justify-space-around align-center">
        <v-btn icon="mdi-skip-previous" variant="text" color="white" @click="soundEngine.prevTrack()"></v-btn>
        
        <v-btn 
            icon 
            :color="isPlaying ? 'secondary' : 'white'" 
            variant="tonal" 
            size="large"
            @click="togglePlay"
        >
            <v-icon size="large">{{ isPlaying ? 'mdi-pause' : 'mdi-play' }}</v-icon>
        </v-btn>
        
        <v-btn icon="mdi-skip-next" variant="text" color="white" @click="soundEngine.nextTrack()"></v-btn>
    </div>

    <!-- Playlist Drawer (Simple List) -->
    <div class="playlist-container mt-2">
        <div 
            v-for="(track, index) in playlist" 
            :key="track.id"
            class="playlist-item d-flex align-center px-2 py-1"
            :class="{ 'active': currentTrack?.id === track.id }"
            @click="soundEngine.playTrack(index)"
        >
            <v-icon size="x-small" class="mr-2" :color="currentTrack?.id === track.id ? 'secondary' : 'grey'">
                {{ currentTrack?.id === track.id && isPlaying ? 'mdi-volume-high' : 'mdi-music-note' }}
            </v-icon>
            <span class="text-caption text-truncate">{{ track.title }}</span>
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useDraggable } from '@vueuse/core'
import { useSoundEngine } from '../../stores/soundEngine' // Adjust path if needed
import { storeToRefs } from 'pinia'

const props = defineProps(['visible'])
const emit = defineEmits(['close'])

const soundEngine = useSoundEngine()
const { playlist, currentTrack, isPlaying } = storeToRefs(soundEngine)

const ampRef = ref(null)

// [FIX] Temporary static style to prevent setup crash
const style = ref({ left: '100px', top: '100px' })

/*
// Values for centered start
const { style } = useDraggable(ampRef, {
  initialValue: { x: window.innerWidth / 2 - 125, y: window.innerHeight / 2 - 150 },
  preventDefault: true,
  handle: '.amp-header' // Only drag from header
})
*/

const togglePlay = () => {
    if (isPlaying.value) {
        soundEngine.pauseTrack()
    } else {
        soundEngine.resumeTrack()
    }
}

onMounted(() => {
    soundEngine.loadPlaylist()
})
</script>

<style scoped>
.nexus-amp {
    position: fixed;
    width: 280px;
    background: #111;
    border: 1px solid #333;
    border-radius: 8px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.8);
    z-index: 9995; /* Above backpack but below critical overlays if any */
    padding-bottom: 10px;
    color: #fff;
    max-height: 450px;
    display: flex;
    flex-direction: column;
}

.amp-header {
    background: #222;
    padding: 5px 10px;
    cursor: grab;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    border-bottom: 1px solid #333;
}
.amp-header:active {
    cursor: grabbing;
}

.amp-display {
    background: #000;
    border: 1px inset #333;
    margin: 10px;
    border-radius: 4px;
}

.visualizer {
    height: 30px;
    gap: 3px;
    opacity: 0.3;
}
.visualizer.active {
    opacity: 1;
}

.bar {
    width: 8px;
    background: #00E676; /* Secondary Color */
    border-radius: 2px;
    transition: height 0.1s ease;
    animation: bounce 0.5s infinite alternate;
}
/* Randomize animations for fake viz effect */
.bar:nth-child(1) { animation-duration: 0.4s; }
.bar:nth-child(2) { animation-duration: 0.6s; }
.bar:nth-child(3) { animation-duration: 0.3s; }
.bar:nth-child(4) { animation-duration: 0.5s; }
.bar:nth-child(5) { animation-duration: 0.7s; }
.bar:nth-child(6) { animation-duration: 0.4s; }
.bar:nth-child(7) { animation-duration: 0.6s; }

@keyframes bounce {
    0% { height: 10%; }
    100% { height: 90%; }
}
.visualizer:not(.active) .bar {
    animation: none;
    height: 5% !important;
}

.playlist-container {
    overflow-y: auto;
    flex: 1;
    /* Custom Scrollbar */
    scrollbar-width: thin;
    scrollbar-color: #333 #111;
}

.playlist-item {
    cursor: pointer;
    border-bottom: 1px solid #222;
}
.playlist-item:hover {
    background: #222;
}
.playlist-item.active {
    color: #00E676;
    background: rgba(0, 230, 118, 0.1);
}

.hint-ticker {
    border-radius: 4px;
    font-family: monospace;
}
</style>
