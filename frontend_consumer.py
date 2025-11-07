# frontend_consumer.py
import asyncio
import websockets
import json

async def consume_realtime(topic: str):
    """
    Connects to the FastAPI WebSocket and prints real-time messages.
    """
    # URL for the WebSocket endpoint
    # Assumes backend is running on 127.0.0.1:8000
    uri = f"ws://127.0.0.1:8000/ws/consume/{topic}"
    
    print(f"--- Connecting to {uri} ---")
    
    try:
        async with websockets.connect(uri) as websocket:
            while True:
                try:
                    message_str = await websocket.recv()
                    message = json.loads(message_str)
                    
                    if "status" in message:
                        print(f"[SYSTEM]: {message['status']} (Topic: {message.get('topic', topic)})")
                    elif "error" in message:
                        print(f"[ERROR]: {message['error']}")
                        break
                    else:
                        print(f"[MESSAGE]: {message}")
                        
                except websockets.exceptions.ConnectionClosed:
                    print("--- Connection closed by server ---")
                    break
                except json.JSONDecodeError:
                    print(f"[RAW]: {message_str}")

    except Exception as e:
        print(f"--- Failed to connect or connection lost: {e} ---")

if __name__ == "__main__":
    # Change 'my-test-topic' to the topic you want to listen to
    TOPIC_TO_WATCH = "my-test-topic" 
    
    # Create the topic first using the Streamlit UI or publish to it
    
    print(f"Attempting to listen to topic: '{TOPIC_TO_WATCH}'")
    print("Press CTRL+C to stop.")
    
    try:
        asyncio.run(consume_realtime(TOPIC_TO_WATCH))
    except KeyboardInterrupt:
        print("\n--- Consumer stopped ---")