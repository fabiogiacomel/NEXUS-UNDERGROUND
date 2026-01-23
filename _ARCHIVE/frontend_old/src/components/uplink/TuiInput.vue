<template>
  <div class="input-wrapper">
    <div class="prompt-line">
      <span class="prompt">></span>
      <input 
        ref="inputRef"
        :value="modelValue"
        @input="$emit('update:modelValue', $event.target.value)"
        @keyup.enter="$emit('submit')"
        :placeholder="placeholder"
        :maxlength="maxlength"
        class="tui-input"
        type="text"
        autocomplete="off"
      />
      <span class="blinking-cursor">_</span>
    </div>
    <div v-if="error" class="error-msg">
      [ERROR]: {{ error }}
    </div>
    <button v-if="showSubmit" class="submit-btn" @click="$emit('submit')">
      {{ submitLabel }}
    </button>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'

const props = defineProps({
  modelValue: String,
  placeholder: String,
  maxlength: { type: Number, default: 20 },
  error: String,
  submitLabel: { type: String, default: 'CONFIRM' },
  showSubmit: { type: Boolean, default: true },
  autoFocus: { type: Boolean, default: true }
})

defineEmits(['update:modelValue', 'submit'])

const inputRef = ref(null)

onMounted(() => {
  if (props.autoFocus && inputRef.value) {
    inputRef.value.focus()
  }
})
</script>

<style scoped>
.input-wrapper {
  width: 100%;
  max-width: 400px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.prompt-line {
  display: flex;
  align-items: center;
  width: 100%;
  border-bottom: 2px solid #0f0;
  padding-bottom: 5px;
  position: relative;
}

.prompt {
  font-size: 2rem;
  color: #0f0;
  margin-right: 10px;
  font-family: 'VT323', monospace;
}

.tui-input {
  flex: 1;
  background: transparent;
  border: none;
  font-family: 'VT323', monospace;
  font-size: 2rem;
  color: #0f0;
  text-transform: uppercase;
  outline: none;
  text-align: left;
}

.tui-input::placeholder {
  color: rgba(0, 255, 0, 0.3);
}

.blinking-cursor {
  font-size: 2rem;
  color: #0f0;
  animation: blink 1s step-end infinite;
}

.error-msg {
  color: #f00;
  font-family: 'Courier New', monospace;
  font-size: 0.9rem;
  width: 100%;
  text-align: left;
  border-left: 3px solid #f00;
  padding-left: 10px;
  background: rgba(255, 0, 0, 0.1);
}

.submit-btn {
  background: #000;
  color: #0f0;
  border: 1px solid #0f0;
  padding: 10px 30px;
  font-family: 'VT323', monospace;
  font-size: 1.5rem;
  cursor: pointer;
  transition: all 0.2s;
  width: 100%;
}

.submit-btn:hover {
  background: #0f0;
  color: #000;
}

@keyframes blink { 50% { opacity: 0; } }
</style>
