<template>
  <div class="terminal-wrapper elevation-5">
    <div ref="terminalContainer" class="terminal-container"></div>
  </div>
</template>

<script setup>
import { onMounted, onBeforeUnmount, ref } from 'vue'
import { Terminal } from 'xterm'
import 'xterm/css/xterm.css'
import io from 'socket.io-client'

const terminalContainer = ref(null)
let term = null
let socket = null

onMounted(() => {
  term = new Terminal({
    cursorBlink: true,
    theme: {
      background: '#0a0a0a',
      foreground: '#00ff00',
      cursor: '#00ff00',
      selection: '#rgba(0, 255, 0, 0.3)'
    },
    fontFamily: 'Courier New, monospace',
    fontSize: 16,
    rows: 24,
    cols: 80
  })
  
  term.open(terminalContainer.value)
  term.write('Initializing Nexus Uplink...\r\n')

  // Connect to backend (adjust to 127.0.0.1 if needed)
  socket = io('http://127.0.0.1:8000') 

  socket.on('connect', () => {
    term.clear()
    term.write('\r\n[+] SECURE CONNECTION ESTABLISHED.\r\n')
    term.write('Nexus OS v1.0.0 (Unauthorized Access Prohibited)\r\n')
    term.write('Identify yourself.\r\n\r\n')
    term.write('$ ')
  })

  socket.on('terminal_output', (data) => {
    if (data.lines) {
        data.lines.forEach(line => {
            term.write(line + '\r\n')
        })
    }
    term.write('$ ')
  })
  
  socket.on('hud_update', (data) => {
      term.write(`\r\n[SYSTEM NOTICE] ${data.msg}\r\n$ `)
  })

  socket.on('disconnect', () => {
    term.write('\r\n[-] CONNECTION LOST.\r\n')
  })

  let commandBuffer = ''
  term.onData(e => {
    if (e === '\r') { // Enter
        term.write('\r\n')
        if (commandBuffer.trim()) {
             socket.emit('terminal_input', { cmd: commandBuffer.trim() })
             // Note: local echo is handled, or we can wait for server echo? 
             // Logic in main.py includes "echo for now".
             // Actually currently server echoes: "term.write(line + '\r\n')" 
             // But usually you want local echo for typing characters (handled below) 
             // and then output from server.
        } else {
            term.write('$ ')
        }
        commandBuffer = ''
    } else if (e === '\u007F') { // Backspace
        if (commandBuffer.length > 0) {
            commandBuffer = commandBuffer.slice(0, -1)
            term.write('\b \b')
        }
    } else {
        commandBuffer += e
        term.write(e)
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
    border: 1px solid #00ff00;
    padding: 2px;
}
.terminal-container {
  width: 100%;
  min-height: 400px;
  background: black;
}
</style>
