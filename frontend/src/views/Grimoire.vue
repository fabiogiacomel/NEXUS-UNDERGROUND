<template>
  <div class="grimoire-container">
    <div class="matrix-bg"></div>
    
    <header>
      <div class="back-link" @click="$router.push('/library')">
         &lt; RETURN TO ARCHIVES
      </div>
      <div class="book-title">{{ bookTitle || 'LOADING_DATA...' }}</div>
      <div class="controls">
          <button @click="prevPage" class="nav-btn">PREV</button>
          <span class="location">{{ currentLocation || '---' }}</span>
          <button @click="nextPage" class="nav-btn">NEXT</button>
      </div>
    </header>

    <div class="reader-area" id="reader-area">
        <div v-if="loading" class="loading">
            DECRYPTING CONTENT...
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import ePub from 'epubjs'

const route = useRoute()
const bookId = route.params.id
const bookTitle = ref('')
const loading = ref(true)
const currentLocation = ref('')
let book = null
let rendition = null

const API_URL = window.location.hostname === 'localhost' 
  ? 'http://localhost:8000/api/v1/library' 
  : `http://${window.location.hostname}:8000/api/v1/library`

onMounted(async () => {
    const bookUrl = `${API_URL}/books/${bookId}/download`
    
    try {
        // Fetch as ArrayBuffer to ensure epubjs treats it as a binary archive
        // preventing 404s on META-INF/container.xml
        const response = await fetch(bookUrl)
        if (!response.ok) throw new Error('Network response was not ok')
        const arrayBuffer = await response.arrayBuffer()

        book = ePub(arrayBuffer)
        
        // Wait for book to be ready
        await book.ready

        // Render to the div
        rendition = book.renderTo("reader-area", {
            width: "100%",
            height: "100%",
            flow: "scrolled-doc",
            manager: "default"
        })

        // Apply dark matrix theme
        rendition.themes.register("matrix", {
            "body": { 
                "background": "#050505", 
                "color": "#0f0",
                "font-family": "'Courier New', monospace",
                "padding": "0 2rem"
            },
            "p": {
                "font-size": "1.2rem",
                "line-height": "1.6",
                "color": "#0f0"
            },
            "h1, h2, h3, h4": {
                "font-family": "'VT323', monospace",
                "color": "#fff",
                "text-shadow": "0 0 5px #0f0"
            },
            "code, pre": {
                 "background": "#111",
                 "border": "1px solid #333",
                 "color": "#0f0"
            }
        })

        // Display
        await rendition.display()
        rendition.themes.select("matrix")
        
        loading.value = false
        
        // Get metadata
        const metadata = await book.loaded.metadata
        bookTitle.value = metadata.title

        // Track location
        rendition.on("relocated", (location) => {
            currentLocation.value = `${location.start.displayed.page}/${location.start.displayed.total}`
             if (location.start.percentage) {
                 currentLocation.value = `${Math.round(location.start.percentage * 100)}%`
             }
        })

    } catch (e) {
        console.error("Failed to load Grimoire:", e)
        bookTitle.value = "DECRYPTION FAILED"
        loading.value = false
    }
})

function prevPage() {
    if (rendition) rendition.prev()
}

function nextPage() {
    if (rendition) rendition.next()
}

// Basic keyboard navigation
function handleKeydown(e) {
    if (e.key === "ArrowLeft") prevPage()
    if (e.key === "ArrowRight") nextPage()
}

window.addEventListener("keydown", handleKeydown)

onUnmounted(() => {
    window.removeEventListener("keydown", handleKeydown)
    if (book) book.destroy()
})

</script>

<style scoped>
.grimoire-container {
  background: #050505;
  color: #0f0;
  font-family: 'Courier New', monospace;
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
}

.matrix-bg {
    position: absolute;
    top: 0; left: 0; width: 100%; height: 100%;
    background: 
        repeating-linear-gradient(0deg, transparent 0, transparent 1px, #0f0 1px, #0f0 2px);
    background-size: 100% 4px;
    opacity: 0.05;
    pointer-events: none;
    z-index: 0;
}

header {
  height: 60px;
  border-bottom: 2px solid #0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 2rem;
  z-index: 10;
  background: #050505;
}

.back-link {
    cursor: pointer;
    font-weight: bold;
    opacity: 0.7;
    flex: 1;
}
.back-link:hover { opacity: 1; text-decoration: underline; }

.book-title {
    font-family: 'VT323', monospace;
    font-size: 1.5rem;
    text-shadow: 0 0 5px #0f0;
    flex: 2;
    text-align: center;
}

.controls {
    flex: 1;
    display: flex;
    justify-content: flex-end;
    align-items: center;
    gap: 1rem;
}

.nav-btn {
    background: transparent;
    border: 1px solid #333;
    color: #0f0;
    padding: 5px 15px;
    cursor: pointer;
    font-family: inherit;
}
.nav-btn:hover {
    background: #0f0;
    color: #000;
}

.reader-area {
    flex: 1;
    position: relative;
    z-index: 1;
    overflow: hidden; /* epubjs handles scroll usually */
    /* Center container if not full width */
}

/* Deep selector for epubjs iframe content if not using Shadow DOM, 
   but epubjs usually isolates. We used theme registration above. */

.loading {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100%;
    font-size: 2rem;
    animation: blink 1s infinite;
}

@keyframes blink { 50% { opacity: 0; } }

</style>
