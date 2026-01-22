<template>
  <div class="library-container">
    <div class="matrix-bg"></div>
    
    <header>
      <div class="back-link" @click="$router.push('/dashboard')">
         &lt; RETURN TO GENESIS
      </div>
      <h1>// NEXUS ARCHIVES_</h1>
    </header>

    <div class="content">
      <div v-if="loading" class="loading">
        ACCESSING DATABASE...
      </div>

      <div v-else class="book-grid">
        <div v-for="book in books" :key="book.id" class="book-card">
          <div class="book-icon">
             📖
          </div>
          <div class="book-info">
            <h3>{{ book.title }}</h3>
            <div class="author">By: {{ book.author }}</div>
            <p class="desc">{{ book.description }}</p>
          </div>
          <div class="book-actions">
            <button @click="openBook(book.id)" class="download-btn" style="margin-bottom: 0.5rem;">
               [ READ_DATA ]
            </button>
            <button @click="downloadBook(book.id)" class="download-btn">
              [ DOWNLOAD_DATA ]
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const books = ref([])
const loading = ref(true)

const API_URL = window.location.hostname === 'localhost' 
  ? 'http://localhost:8000/api/v1/library' 
  : `http://${window.location.hostname}:8000/api/v1/library`

onMounted(async () => {
  try {
    const res = await fetch(`${API_URL}/books`)
    if (res.ok) {
       books.value = await res.json()
    }
  } catch (e) {
    console.error("Library Offline", e)
  } finally {
    loading.value = false
  }
})



function downloadBook(bookId) {
    window.open(`${API_URL}/books/${bookId}/download`, '_blank')
}

function openBook(bookId) {
    // Open in Grimoire Reader
    // We use router push, assuming we have access to router via template or composable
    // Ideally we should import router, but let's use the template method or add router to script
    window.location.href = `/grimoire/${bookId}` 
}
</script>

<style scoped>
.library-container {
  background: #050505;
  color: #0f0;
  font-family: 'Courier New', monospace;
  min-height: 100vh;
  padding: 2rem;
  position: relative;
  overflow: hidden;
}

.matrix-bg {
    position: absolute;
    top: 0; left: 0; width: 100%; height: 100%;
    background: 
        linear-gradient(rgba(0, 20, 0, 0.9), rgba(0, 0, 0, 0.9)),
        repeating-linear-gradient(0deg, transparent 0, transparent 1px, #0f0 1px, #0f0 2px);
    background-size: 100% 4px;
    opacity: 0.1;
    pointer-events: none;
    z-index: 0;
}

header {
  position: relative;
  z-index: 10;
  border-bottom: 2px solid #0f0;
  padding-bottom: 1rem;
  margin-bottom: 3rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.back-link {
    cursor: pointer;
    font-weight: bold;
    opacity: 0.7;
}
.back-link:hover { opacity: 1; text-decoration: underline; }

h1 {
    font-family: 'VT323', monospace;
    font-size: 3rem;
    margin: 0;
    text-shadow: 0 0 10px #0f0;
}

.content {
  position: relative;
  z-index: 10;
}

.book-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 2rem;
}

.book-card {
    border: 1px solid #333;
    background: rgba(0, 20, 0, 0.5);
    padding: 1.5rem;
    display: flex;
    flex-direction: column;
    gap: 1rem;
    transition: all 0.3s;
}

.book-card:hover {
    border-color: #0f0;
    box-shadow: 0 0 15px rgba(0, 255, 0, 0.2);
    transform: translateY(-2px);
}

.book-icon {
    font-size: 3rem;
    text-align: center;
    margin-bottom: 0.5rem;
}

.book-info h3 {
    margin: 0 0 0.5rem 0;
    font-size: 1.4rem;
    color: #fff;
}

.author {
    font-style: italic;
    color: #888;
    margin-bottom: 1rem;
}

.desc {
    font-size: 0.9rem;
    line-height: 1.4;
    color: #bbb;
}

.download-btn {
    width: 100%;
    padding: 10px;
    background: transparent;
    border: 1px solid #0f0;
    color: #0f0;
    font-family: inherit;
    font-weight: bold;
    cursor: pointer;
    text-transform: uppercase;
    transition: background 0.2s;
}

.download-btn:hover {
    background: #0f0;
    color: #000;
}

.loading {
    text-align: center;
    font-size: 2rem;
    animation: blink 1s infinite;
}

@keyframes blink { 50% { opacity: 0; } }
</style>
