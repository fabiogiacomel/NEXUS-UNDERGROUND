import socketio
import asyncio

sio = socketio.AsyncClient()

async def start_server():
    try:
        await sio.connect('http://127.0.0.1:8000')
    except Exception as e:
        print(f"Connection failed: {e}")
        return

    print('my sid is', sio.sid)

    @sio.event
    async def terminal_output(data):
        print('Received output:', data)

    @sio.event
    async def hud_update(data):
        print('Received HUD update:', data)

    # 1. AI: Help (Should trigger Mentor / Offline Msg)
    print("--- 1. Testing AI Mentor (Help) ---")
    await sio.emit('terminal_input', {'cmd': 'help'})
    await asyncio.sleep(6) # Wait > 5s timeout

    # 2. AI: Failure (Should trigger Gatekeeper / Offline Msg)
    print("--- 2. Testing AI Gatekeeper (Failure) ---")
    await sio.emit('terminal_input', {'cmd': 'exploit'})
    await asyncio.sleep(6) # Wait > 5s timeout

    await sio.disconnect()

if __name__ == '__main__':
    asyncio.run(start_server())
