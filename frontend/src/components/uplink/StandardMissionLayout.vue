<template>
  <div class="mission-layout">
    <!-- HEADER (ALWAYS VISIBLE) -->
    <header class="layout-header">
      <div class="mission-info">
        <h1>{{ title }}</h1>
        <div class="status-indicators">
            <slot name="header-meta"></slot>
        </div>
      </div>
    </header>

    <!-- MOBILE TABS (VISIBLE < 768px) -->
    <div class="mobile-tabs" v-if="isMobile">
        <button 
            :class="{ active: activeTab === 'INTEL' }" 
            @click="activeTab = 'INTEL'"
        >
            📂 INTEL
        </button>
        <button 
            :class="{ active: activeTab === 'COMMS', 'has-notification': unreadMessages }" 
            @click="activeTab = 'COMMS'"
        >
            💬 COMMS
        </button>
    </div>

    <!-- MAIN CONTENT -->
    <main class="layout-content">
        <!-- INTEL COLUMN -->
        <section class="intel-col" :class="{ 'hidden-mobile': isMobile && activeTab !== 'INTEL' }">
            <slot name="intel"></slot>
        </section>

        <!-- CHAT COLUMN -->
        <section class="chat-col" :class="{ 'hidden-mobile': isMobile && activeTab !== 'COMMS' }">
            <slot name="chat"></slot>
        </section>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const props = defineProps({
    title: String,
    unreadMessages: Boolean
})

const activeTab = ref('INTEL')
const isMobile = ref(false)

function checkMobile() {
    isMobile.value = window.innerWidth < 1024 // Matches CSS media query
}

onMounted(() => {
    checkMobile()
    window.addEventListener('resize', checkMobile)
})

onUnmounted(() => {
    window.removeEventListener('resize', checkMobile)
})
</script>

<style scoped>
.mission-layout {
    display: flex;
    flex-direction: column;
    height: 100vh;
    background: #050505;
    color: #0f0;
    overflow: hidden; /* Prevent body scroll, handle internally */
    font-family: 'Courier New', monospace;
}

.layout-header {
    background: #0a0a0a;
    border-bottom: 2px solid #333;
    padding: 10px 20px;
    flex-shrink: 0;
}

.mission-info h1 {
    font-size: 1.2rem;
    margin: 0;
    color: #fff;
    text-transform: uppercase;
    letter-spacing: 2px;
}

.mobile-tabs {
    display: flex;
    background: #111;
    border-bottom: 1px solid #333;
    flex-shrink: 0;
}

.mobile-tabs button {
    flex: 1;
    background: transparent;
    border: none;
    color: #666;
    padding: 15px;
    font-family: 'VT323', monospace;
    font-size: 1.2rem;
    border-bottom: 3px solid transparent;
}

.mobile-tabs button.active {
    color: #0f0;
    border-bottom-color: #0f0;
    background: #080808;
}

.mobile-tabs button.has-notification {
    position: relative;
}
.mobile-tabs button.has-notification::after {
    content: "!";
    color: #fff;
    background: #f00;
    border-radius: 50%;
    padding: 2px 6px;
    font-size: 0.8rem;
    position: absolute;
    top: 5px; right: 20%;
}

.layout-content {
    flex: 1;
    display: flex;
    overflow: hidden;
    position: relative;
}

.intel-col, .chat-col {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow-y: auto;
    padding: 20px;
}

.intel-col {
    background: radial-gradient(circle at center, #0a0a0a 0%, #000 100%);
}

.chat-col {
    background: #050505;
    border-left: 1px solid #222;
}

/* MOBILE LOGIC */
.hidden-mobile {
    display: none !important;
}

@media (min-width: 1024px) {
    .mobile-tabs { display: none; }
    
    .layout-content {
        flex-direction: row;
    }

    .intel-col { flex: 6; } /* 60% */
    .chat-col { flex: 4; } /* 40% */
    
    .hidden-mobile { display: flex !important; } /* Always show both on desktop */
}
</style>
