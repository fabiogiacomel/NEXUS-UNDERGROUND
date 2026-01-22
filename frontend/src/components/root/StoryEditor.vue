<template>
  <div class="story-editor">
    <div class="header-panel">
      <h1><span class="glitch">NEXUS</span> ORCHESTRATOR</h1>
      <div class="status">MODE: <span class="blink">ROOT</span></div>
    </div>

    <div class="workspace">
      <!-- Sidebar: Stories Tree -->
      <div class="sidebar elevation-2">
        <h3>Chronicles (Stories)</h3>
        <ul class="tree-view">
          <li v-for="story in stories" :key="story.id" @click="selectStory(story)" :class="{ active: selectedStory?.id === story.id }">
            <span class="icon">book_online</span> {{ story.title }}
          </li>
          <li class="add-btn" @click="createStory">+ New Chronicle</li>
        </ul>
      </div>

      <!-- Main Content: Mission Editor -->
      <div class="main-panel elevation-2" v-if="selectedStory">
        <div class="story-header">
          <input v-model="selectedStory.title" placeholder="Chronicle Title" class="nexus-input title-input" />
          <textarea v-model="selectedStory.description" placeholder="Narrative Context..." class="nexus-input desc-input"></textarea>
        </div>

        <div class="missions-section">
          <h3>Missions (Episodes)</h3>
          <div class="mission-cards">
            <div class="mission-card" v-for="mission in selectedStory.missions" :key="mission.id">
              <input v-model="mission.title" class="mission-title-input" />
              <div class="tasks-list">
                <div v-for="task in mission.tasks" :key="task.id" class="task-item">
                  <span class="check">[]</span> {{ task.description }}
                </div>
                <div class="add-task" @click="addTask(mission)">+ Add Task</div>
              </div>
            </div>
            <div class="mission-card add-card" @click="addMission">
              <div class="center-symbol">+</div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="empty-state" v-else>
        <p>Select or Initialize a Chronicle to began orchestration.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

// Mock Data for now
const stories = ref([
  {
    id: 's1',
    title: 'Week 1: The Awakening',
    description: 'The first cohort of operatives wakes up in the simulation.',
    missions: [
      {
        id: 'm1',
        title: 'M1: Identity Protocol',
        tasks: [
          { id: 't1', description: 'Run whoami' },
          { id: 't2', description: 'Register nickname' }
        ]
      }
    ]
  }
])

const selectedStory = ref(null)

const selectStory = (story) => {
  selectedStory.value = story
}

const createStory = () => {
    const newStory = {
        id: `s${Date.now()}`,
        title: 'New Chronicle',
        description: '',
        missions: []
    }
    stories.value.push(newStory)
    selectedStory.value = newStory
}

const addMission = () => {
    if (!selectedStory.value) return
    if (!selectedStory.value.missions) selectedStory.value.missions = []
    
    selectedStory.value.missions.push({
        id: `m${Date.now()}`,
        title: 'New Mission',
        tasks: []
    })
}

const addTask = (mission) => {
    if (!mission.tasks) mission.tasks = []
    mission.tasks.push({
        id: `t${Date.now()}`,
        description: 'New Objective'
    })
}
</script>

<style scoped>
.story-editor {
    display: flex;
    flex-direction: column;
    height: 100%;
    background: #0a0a0a;
    color: #e0e0e0;
    font-family: 'Fira Code', monospace;
}

.header-panel {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1rem 2rem;
    border-bottom: 1px solid #00ff41;
    background: #000;
}

.header-panel h1 {
    margin: 0;
    font-size: 1.5rem;
    color: #fff;
    letter-spacing: 2px;
}

.glitch {
    color: #00ff41;
    font-weight: bold;
}

.status {
    color: #ff0055;
    font-weight: bold;
}

.blink {
    animation: blinker 1s linear infinite;
}

@keyframes blinker {
    50% { opacity: 0; }
}

.workspace {
    display: flex;
    flex: 1;
    overflow: hidden;
}

.sidebar {
    width: 250px;
    background: #050505;
    border-right: 1px solid #222;
    padding: 1rem;
}

.tree-view {
    list-style: none;
    padding: 0;
}

.tree-view li {
    padding: 10px;
    cursor: pointer;
    border-left: 2px solid transparent;
    transition: all 0.2s;
}

.tree-view li:hover {
    background: #111;
    color: #00ff41;
}

.tree-view li.active {
    border-left: 2px solid #00ff41;
    background: #0a1a0a;
    color: #00ff41;
}

.add-btn {
    color: #666;
    font-style: italic;
}

.main-panel {
    flex: 1;
    padding: 2rem;
    overflow-y: auto;
    background: linear-gradient(45deg, #0a0a0a 0%, #0d0d0d 100%);
}

.nexus-input {
    width: 100%;
    background: transparent;
    border: none;
    border-bottom: 1px solid #333;
    color: #fff;
    padding: 10px;
    margin-bottom: 1rem;
    font-family: inherit;
}

.nexus-input:focus {
    outline: none;
    border-bottom: 1px solid #00ff41;
}

.title-input {
    font-size: 2rem;
    font-weight: bold;
}

.desc-input {
    height: 80px;
    resize: none;
    font-size: 1rem;
    color: #aaa;
}

.missions-section {
    margin-top: 2rem;
}

.mission-cards {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 1.5rem;
}

.mission-card {
    background: #111;
    border: 1px solid #333;
    padding: 1rem;
    border-radius: 4px;
}

.mission-title-input {
    background: transparent;
    border: none;
    border-bottom: 1px solid #333;
    color: #00ff41;
    font-size: 1.2rem;
    width: 100%;
    margin-bottom: 1rem;
}

.task-item {
    font-size: 0.9rem;
    padding: 4px 0;
    border-bottom: 1px dashed #222;
}

.add-task {
    margin-top: 10px;
    color: #666;
    cursor: pointer;
    font-size: 0.8rem;
}

.add-card {
    display: flex;
    justify-content: center;
    align-items: center;
    cursor: pointer;
    border: 1px dashed #333;
}

.add-card:hover {
    border-color: #00ff41;
    color: #00ff41;
}

.center-symbol {
    font-size: 3rem;
}
</style>
