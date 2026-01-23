<template>
  <div class="terminal-wrapper elevation-5" @click="focusTerminal">
    <div ref="terminalContainer" class="terminal-container"></div>
  </div>
</template>

<script setup>
import { onMounted, onBeforeUnmount, ref } from 'vue'
import { Terminal } from 'xterm'
import 'xterm/css/xterm.css'
import io from 'socket.io-client'
import { FitAddon } from 'xterm-addon-fit' 

// [NEW] FitAddon imported to fix sizing if needed, currently optional in comments but handy

const terminalContainer = ref(null)
let term = null
let socket = null
let fitAddon = null

// History Buffer
const commandHistory = ref([])
let historyIndex = -1 // Points to the "next" new slot (length) by default

const focusTerminal = () => {
    if (term) term.focus()
}

const emit = defineEmits(['command'])

onMounted(() => {
  term = new Terminal({
    cursorBlink: true,
    theme: {
      background: '#050505',
      foreground: '#00ff41', // Matrix Green
      cursor: '#00ff41',
      selection: 'rgba(0, 255, 65, 0.3)'
    },
    fontFamily: '"Fira Code", "Courier New", monospace',
    fontSize: 15,
    rows: 25,
    cursorStyle: 'block', // Retro feel
    allowTransparency: true 
  })
  
  fitAddon = new FitAddon()
  term.loadAddon(fitAddon)
  
  term.open(terminalContainer.value)
  fitAddon.fit()
  
  term.write('\x1b[92mInitializing Nexus Uplink...\x1b[0m\r\n')

  // Connect to backend
  // Use relative path so Vite proxy handles it (or Nginx in prod)
  // But for dev we usually need absolute due to port diff (Backend 8000, Frontend 5173)
  // I will use explicit URL for now to ensure connectivity: http://localhost:8000
  socket = io('http://localhost:8000') 

  socket.on('connect', () => {
    term.clear()
    term.write('\r\n\x1b[1;92m[+] SECURE CONNECTION ESTABLISHED.\x1b[0m\r\n')
    term.write('\x1b[2mNexus OS v2.0 (AI Core Online)\x1b[0m\r\n')
    // term.write('Identify yourself.\r\n\r\n') // AI mode handles intro now?
    term.write('$ ')
    term.focus()
  })

  socket.on('terminal_output', (data) => {
    if (data.lines) {
        data.lines.forEach(line => {
            if (line.includes('__CLEAR_SIGNAL__')) {
                term.clear()
            } else {
                // Formatting Fix: Replace \n with \r\n to prevent "stairs" effect
                const formatted = line.replace(/\n/g, '\r\n')
                term.write(formatted + '\r\n')
            }
        })
    }
    term.write('$ ')
  })
  
  socket.on('hud_update', (data) => {
      term.write(`\r\n\x1b[33m[SYSTEM NOTICE] ${data.msg}\x1b[0m\r\n$ `)
  })

  socket.on('disconnect', () => {
    term.write('\r\n\x1b[31m[-] CONNECTION LOST.\x1b[0m\r\n')
  })

  let commandBuffer = ''

  term.onData(e => {
    // console.log("Key:", JSON.stringify(e)) // Debug Keycodes if needed

    if (e === '\r') { // Enter
        term.write('\r\n')
        const cmd = commandBuffer.trim()
        
        if (cmd) {
             // 1. Intercept Client-Side Commands
             if (cmd === 'clear' || cmd === 'cls') {
                 term.clear()
                 term.write('$ ')
                 commandBuffer = ''
                 return
             }
             
             // 2. Emit to Parent (for Client-side Logic)
             emit('command', cmd)

             // 3. Send to Backend
             socket.emit('terminal_input', { cmd: cmd })
             
             // 4. Add to History
             if (commandHistory.value[commandHistory.value.length - 1] !== cmd) {
                 commandHistory.value.push(cmd)
             }
             // Reset Index to end
             historyIndex = commandHistory.value.length
        } else {
            term.write('$ ')
        }
        commandBuffer = ''

    } else if (e === '\u007F') { // Backspace
        if (commandBuffer.length > 0) {
            commandBuffer = commandBuffer.slice(0, -1)
            term.write('\b \b')
        }

    } else if (e === '\x1b[A') { // UP ARROW
        if (historyIndex > 0) {
            historyIndex--
            commandBuffer = commandHistory.value[historyIndex]
            // Erase current line contents: 
            // Assuming we are on the same line. 
            // Better to clear line and reprint prompt + buffer
            term.write(`\x1b[2K\r$ ${commandBuffer}`)
        }

    } else if (e === '\x1b[B') { // DOWN ARROW
        if (historyIndex < commandHistory.value.length) {
            historyIndex++
            if (historyIndex === commandHistory.value.length) {
                commandBuffer = ''
            } else {
                commandBuffer = commandHistory.value[historyIndex]
            }
            term.write(`\x1b[2K\r$ ${commandBuffer}`)
        }

    } else if (e === '\x1b[D' || e === '\x1b[C') {
        // Left/Right Arrow - Placeholder
        
    } else {
        // Printable ASCII or UTF-8
        if (e >= String.fromCharCode(0x20)) {
            commandBuffer += e
            term.write(e)
        }
    }
  })
})

onBeforeUnmount(() => {
  if (term) term.dispose()
  if (socket) socket.disconnect()
})
</script>

<style scoped>
.terminal-wrapper {
    width: 100%;
    height: 100%;
    background: #000;
    /* Removed padding/border for full-screen mobile experience */
    padding: 0; 
    border: none;
    box-shadow: none; 
}

.terminal-container {
  width: 100%;
  height: 100%;
  background: #000; /* Deep Black */
  
  /* CRT Text Effect - Subtle */
  text-shadow: 0 0 2px rgba(0, 255, 65, 0.4);
}

/* Optional Scanline Effect - Kept extremely subtle */
.terminal-wrapper::after {
    content: " ";
    display: block;
    position: absolute;
    top: 0;
    left: 0;
    bottom: 0;
    right: 0;
    background: linear-gradient(
        to bottom,
        rgba(18, 16, 16, 0) 50%,
        rgba(0, 0, 0, 0.05) 50%
    );
    background-size: 100% 4px;
    z-index: 10;
    pointer-events: none;
    opacity: 0.1;
}
</style>
