import uuid
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from app.database import create_session, log_event, get_session_history, update_session_summary
from app.llm_service import create_chat_session, stream_chat_response, generate_summary

app = FastAPI()

@app.get("/")
async def get():
    # Serves the simple frontend
    with open("static/index.html") as f:
        return HTMLResponse(f.read())

async def process_session_end(session_id: str):
    """
    Background Task: Analyzes history and saves summary.
    """
    print(f"Processing summary for session {session_id}...")
    try:
        history = await get_session_history(session_id)
        if history:
            summary = await generate_summary(history)
            await update_session_summary(session_id, summary)
            print(f"Session {session_id} summarized: {summary}")
    except Exception as e:
        print(f"Error processing session end: {e}")

@app.websocket("/ws/session/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    # 1. Generate Session ID
    session_id = str(uuid.uuid4())
    
    await websocket.accept()
    
    # 2. Persist Session Start (Now includes user_id/client_id)
    await create_session(session_id, user_id=client_id)
    
    # 3. Initialize Gemini Chat Session (Maintains its own history)
    chat_session = create_chat_session()

    try:
        while True:
            # 4. Receive User Input
            data = await websocket.receive_text()
            
            # Log User Message to DB
            await log_event(session_id, "user", data)
            
            # 5. Stream LLM Response (Complex Interaction handled inside)
            try:
                await stream_chat_response(chat_session, data, session_id, websocket.send_json)
            except Exception as e:
                print(f"Error in stream: {e}")
                await websocket.send_json({"type": "info", "content": f"Error: {str(e)}"})
            
    except WebSocketDisconnect:
        print(f"Client {client_id} disconnected")
        # 6. Post-Session Processing (Async Task)
        asyncio.create_task(process_session_end(session_id))