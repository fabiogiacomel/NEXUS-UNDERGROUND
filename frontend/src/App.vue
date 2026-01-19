<template>
  <v-app theme="dark">
    <v-main class="bg-black">
      <v-container fluid class="fill-height align-start">
      <router-view />
      <TacticalOverlay />
      <GhostBackpack @open-amp="ampVisible = true" />
      <NexusAmp :visible="ampVisible" @close="ampVisible = false" />
      </v-container>
    </v-main>
  </v-app>
</template>

<script setup>
// Terminal is now loaded via Router
import TacticalOverlay from './components/hud/TacticalOverlay.vue'
import GhostBackpack from './components/hud/GhostBackpack.vue'
import NexusAmp from './components/hud/NexusAmp.vue'
import { useSoundEngine } from './stores/soundEngine'
import { onMounted, ref } from 'vue'

const soundEngine = useSoundEngine()
const ampVisible = ref(false)

onMounted(() => {
    console.log("Nexus Sound Engine: ONLINE")
    // soundEngine.playStartup() // Optional: Enable if desired
})
</script>

<style>
.bg-black {
    background-color: #000 !important;
}
</style>
