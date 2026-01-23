<template>
  <v-app>
    <v-main class="nexus-main">
      <GhostBackpack @open-amp="handleOpenAmp" />
      <router-view />
    </v-main>
  </v-app>
</template>

<script setup>
import { ref } from 'vue'
import GhostBackpack from './components/hud/GhostBackpack.vue'

const handleOpenAmp = () => {
    console.log("Open AMP Notebook - Not Implemented yet")
}
</script>

<style>
/* Global Dark Theme overrides */
html, body {
    margin: 0;
    padding: 0;
    background: #000;
    color: #00ff41;
    height: 100vh;
    overflow: hidden;
}

.nexus-main {
    background: black;
    height: 100vh;
}
</style>
