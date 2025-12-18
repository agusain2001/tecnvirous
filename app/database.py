import os
from datetime import datetime, timezone
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")

if not url or not key:
    raise ValueError("Supabase credentials not found in .env")

supabase: Client = create_client(url, key)

async def create_session(session_id: str, user_id: str):
    """Creates the initial session record with user_id."""
    data = {
        "session_id": session_id,
        "user_id": user_id,
        "start_time": datetime.now(timezone.utc).isoformat()
    }
    supabase.table("sessions").insert(data).execute()

async def log_event(session_id: str, role: str, content: str):
    """Logs granular events to the logs table."""
    # Ensure content is a string
    if not isinstance(content, str):
        content = str(content)
        
    data = {
        "session_id": session_id,
        "role": role,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    supabase.table("logs").insert(data).execute()

async def update_session_summary(session_id: str, summary: str):
    """Finalizes the session with summary and duration."""
    # Fetch start time to calculate duration
    session_data = supabase.table("sessions").select("start_time").eq("session_id", session_id).execute()
    
    if session_data.data:
        start_time_str = session_data.data[0]['start_time']
        start_time = datetime.fromisoformat(start_time_str)
        end_time = datetime.now(timezone.utc)
        duration = int((end_time - start_time).total_seconds())
    else:
        end_time = datetime.now(timezone.utc)
        duration = 0

    update_data = {
        "end_time": end_time.isoformat(),
        "summary": summary,
        "duration_seconds": duration
    }
    supabase.table("sessions").update(update_data).eq("session_id", session_id).execute()

async def get_session_history(session_id: str):
    """Fetches history for summarization context."""
    response = supabase.table("logs").select("role, content").eq("session_id", session_id).order("created_at").execute()
    return response.data