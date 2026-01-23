<template>
  <div class="grimoire-container">
    <div class="papyrus-bg"></div>
    <div class="vignette"></div>
    
    <header>
      <div class="back-link" @click="$router.push('/library')">
         &lt; RETURN TO ARCHIVES
      </div>
      <div class="book-title">{{ bookTitle || 'DECRYPTING ARTIFACT...' }}</div>
      <div class="controls">
          <button @click="prevPage" class="nav-btn">PREV</button>
          <span class="location">{{ currentLocation || '---' }}</span>
          <button @click="nextPage" class="nav-btn">NEXT</button>
      </div>
    </header>

    <div class="reader-viewport">
        <div class="reader-area" id="reader-area">
            <div v-if="loading" class="loading">
                <div class="spinner"></div>
                UNROLLING SCROLL...
            </div>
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
        const response = await fetch(bookUrl)
        if (!response.ok) throw new Error('Network response was not ok')
        const arrayBuffer = await response.arrayBuffer()

        book = ePub(arrayBuffer)
        await book.ready

        // Render with slight margins
        rendition = book.renderTo("reader-area", {
            width: "100%",
            height: "100%",
            flow: "scrolled-doc",
            manager: "default"
        })

        // Ancient Cyber Theme
        rendition.themes.register("papyrus", {
            "body": { 
                "background": "transparent", 
                "color": "#1a1a1a", /* Dark Ink */
                "font-family": "'Courier New', monospace",
                "padding": "0 10%", /* Central column */
                "font-weight": "bold"
            },
            "p": {
                "font-size": "1.3rem",
                "line-height": "1.8",
                "color": "#111",
                "text-shadow": "0 0 1px rgba(0,255,0,0.2)" /* Subtle Cyber Glint */
            },
            "h1, h2, h3": {
                "font-family": "'Rajdhani', sans-serif",
                "color": "#000",
                "border-bottom": "2px solid #0f0",
                "text-transform": "uppercase"
            },
            "code, pre": {
                 "background": "rgba(0, 20, 0, 0.1)",
                 "border": "1px dashed #0f0",
                 "color": "#004d00",
                 "padding": "5px"
            }
        })

        await rendition.display()
        rendition.themes.select("papyrus")
        
        loading.value = false
        const metadata = await book.loaded.metadata
        bookTitle.value = metadata.title

        rendition.on("relocated", (location) => {
            currentLocation.value = `${location.start.displayed.page}/${location.start.displayed.total}`
             if (location.start.percentage) {
                 currentLocation.value = `${Math.round(location.start.percentage * 100)}%`
             }
        })

    } catch (e) {
        console.error("Failed to load Grimoire:", e)
        bookTitle.value = "ARTIFACT CORRUPTED"
        loading.value = false
    }
})

function prevPage() { if (rendition) rendition.prev() }
function nextPage() { if (rendition) rendition.next() }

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
  background: #0d0d0c; /* Dark Canvas */
  color: #000;
  font-family: 'Courier New', monospace;
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
}

.papyrus-bg {
    position: absolute;
    top: 0; left: 0; width: 100%; height: 100%;
    background-image: url('@/assets/papyrus_texture.png');
    background-size: cover;
    background-position: center;
    opacity: 0.9;
    z-index: 0;
    /* Blend with base for dark mode feel */
    mix-blend-mode: luminosity; 
}

.vignette {
    position: absolute;
    top: 0; left: 0; width: 100%; height: 100%;
    background: radial-gradient(circle, transparent 40%, #000 100%);
    pointer-events: none;
    z-index: 1;
}

header {
  height: 70px;
  border-bottom: 2px solid #554433;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 2rem;
  z-index: 10;
  background: rgba(10, 5, 0, 0.8);
  color: #cbb;
  backdrop-filter: blur(5px);
}

.back-link {
    cursor: pointer;
    font-weight: bold;
    color: #a86;
    flex: 1;
}
.back-link:hover { color: #fff; text-decoration: underline; }

.book-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 1.8rem;
    color: #eec;
    text-shadow: 0 0 10px #a83;
    flex: 2;
    text-align: center;
    letter-spacing: 2px;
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
    border: 1px solid #a86;
    color: #a86;
    padding: 5px 15px;
    cursor: pointer;
    font-family: 'Rubik', sans-serif;
    font-weight: bold;
    transition: all 0.2s;
}
.nav-btn:hover {
    background: #a86;
    color: #000;
    box-shadow: 0 0 10px #a86;
}

.location {
    color: #887;
    font-family: monospace;
}

.reader-viewport {
    flex: 1;
    position: relative;
    z-index: 2;
    overflow: hidden;
    padding: 2rem;
    display: flex;
    justify-content: center;
}

.reader-area {
    width: 100%;
    max-width: 900px; /* Readability width */
    height: 100%;
    /* Create a "sheet" effect within the view if desired, or just text on full bg */
    background: rgba(255, 250, 240, 0.05);
    box-shadow: 0 0 20px rgba(0,0,0,0.5);
    border-left: 1px solid rgba(0,255,0,0.1);
    border-right: 1px solid rgba(0,255,0,0.1);
}

.loading {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    height: 100%;
    font-size: 1.5rem;
    font-weight: bold;
    color: #0f0;
    text-shadow: 0 0 5px #000;
}

.spinner {
    width: 40px; height: 40px;
    border: 3px solid transparent;
    border-top: 3px solid #0f0;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin-bottom: 1rem;
}

@keyframes spin { 100% { transform: rotate(360deg); } }
</style>
