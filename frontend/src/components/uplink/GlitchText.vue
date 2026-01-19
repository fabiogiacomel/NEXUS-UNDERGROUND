<template>
  <div class="glitch-wrapper">
    <h1 class="glitch" :data-text="text">{{ text }}</h1>
    <p v-if="subtext" class="subtext">{{ subtext }}</p>
  </div>
</template>

<script setup>
defineProps({
  text: String,
  subtext: String
})
</script>

<style scoped>
.glitch-wrapper {
  text-align: center;
  margin-bottom: 2rem;
}

.glitch {
  font-family: 'VT323', monospace;
  font-size: 3rem;
  color: #0f0;
  position: relative;
  text-shadow: 0 0 5px #0f0;
}

.glitch::before,
.glitch::after {
  content: attr(data-text);
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: #000;
}

.glitch::before {
  left: 2px;
  text-shadow: -1px 0 #f00;
  animation: glitch-anim-1 2s infinite linear alternate-reverse;
}

.glitch::after {
  left: -2px;
  text-shadow: -1px 0 #00f;
  animation: glitch-anim-2 3s infinite linear alternate-reverse;
}

.subtext {
  font-family: 'Courier New', monospace;
  font-size: 1rem;
  color: #0f0;
  opacity: 0.8;
  margin-top: 0.5rem;
}

@keyframes glitch-anim-1 {
  0% { clip-path: inset(20% 0 80% 0); }
  20% { clip-path: inset(60% 0 10% 0); }
  40% { clip-path: inset(40% 0 50% 0); }
  60% { clip-path: inset(80% 0 5% 0); }
  80% { clip-path: inset(10% 0 70% 0); }
  100% { clip-path: inset(30% 0 20% 0); }
}

@keyframes glitch-anim-2 {
  0% { clip-path: inset(10% 0 60% 0); }
  20% { clip-path: inset(80% 0 5% 0); }
  40% { clip-path: inset(30% 0 20% 0); }
  60% { clip-path: inset(15% 0 80% 0); }
  80% { clip-path: inset(55% 0 10% 0); }
  100% { clip-path: inset(40% 0 30% 0); }
}
</style>
