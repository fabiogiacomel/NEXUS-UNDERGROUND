import socketio
import asyncio

sio = socketio.AsyncClient()

@sio.event
async def connect():
    print('[+] Connected to Nexus Hive')
    # Trigger help
    print('[*] Sending: help')
    await sio.emit('terminal_input', {'cmd': 'help'})

@sio.event
async def terminal_output(data):
    print(f'[<] Received: {data}')
    lines = data.get('lines', [])
    for line in lines:
        print(f"    {line}")
    await sio.disconnect()

async def main():
    try:
        await sio.connect('http://localhost:8000')
        await sio.wait()
    except Exception as e:
        print(f"[!] Error: {e}")

if __name__ == '__main__':
    asyncio.run(main())
