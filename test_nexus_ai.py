import httpx
import asyncio

async def test_ollama():
    url = "http://localhost:11434/api/chat"
    payload = {
        "model": "llama3.1",
        "messages": [{"role": "user", "content": "Hello"}],
        "stream": False
    }
    print(f"Connecting to {url}...")
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json=payload, timeout=5.0)
            print(f"Status: {resp.status_code}")
            print(f"Body: {resp.text}")
    except Exception as e:
        print(f"ERROR: {repr(e)}")

if __name__ == "__main__":
    asyncio.run(test_ollama())
