<template>
  <button 
    class="pill-btn" 
    :class="variant"
    @click="$emit('select')"
  >
    <span class="icon">{{ icon }}</span>
    <div class="info">
      <span class="title">{{ title }}</span>
      <span class="desc">{{ description }}</span>
    </div>
  </button>
</template>

<script setup>
defineProps({
  variant: { type: String, default: 'blue' }, // 'blue', 'red', 'ethical', 'malicious'
  icon: { type: String, default: '💊' },
  title: String,
  description: String
})
</script>

<style scoped>
.pill-btn {
  display: flex;
  align-items: center;
  gap: 15px;
  background: rgba(0, 0, 0, 0.9);
  border: 1px solid #333;
  padding: 15px;
  margin: 10px 0;
  width: 100%;
  cursor: pointer;
  transition: all 0.3s ease;
  font-family: 'VT323', monospace;
  text-align: left;
}

.pill-btn:hover {
  transform: translateX(10px);
}

.icon {
  font-size: 2rem;
}

.info {
  display: flex;
  flex-direction: column;
}

.title {
  font-size: 1.5rem;
  font-weight: bold;
  color: #fff;
}

.desc {
  font-size: 1rem;
  color: #aaa;
}

/* VARIANTS */
.blue { border-color: #00f; box-shadow: -2px 0 #00f; }
.blue:hover { box-shadow: 0 0 15px #00f; }

.red { border-color: #f00; box-shadow: -2px 0 #f00; }
.red:hover { box-shadow: 0 0 15px #f00; }

.ethical { border-color: #0f0; box-shadow: -2px 0 #0f0; }
.ethical .title { color: #0f0; }
.ethical:hover { box-shadow: 0 0 15px #0f0; background: rgba(0,255,0,0.1); }

.malicious { border-color: #f00; box-shadow: -2px 0 #f00; }
.malicious .title { color: #f66; }
.malicious:hover { box-shadow: 0 0 15px #f00; background: rgba(255,0,0,0.1); }
</style>
