import os
import google.generativeai as genai
from google.generativeai.types import content_types
from collections.abc import Iterable
from app.database import log_event

# Configure Gemini
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

genai.configure(api_key=GEMINI_API_KEY)

# --- 1. Define the Tool ---
# The actual Python function implementation
def check_inventory(product_name: str):
    """
    Get the stock status of a product.
    
    Args:
        product_name: The name of the product (e.g., 'Laptop', 'Mouse').
    """
    # Mock database logic
    stock = {
        "laptop": 15,
        "mouse": 42,
        "keyboard": 0
    }
    key = product_name.lower()
    if key in stock:
        return f"Inventory System: {product_name} is in stock. Quantity: {stock[key]}."
    else:
        return f"Inventory System: {product_name} is out of stock or unknown."

# Tool configuration for Gemini
tools = [check_inventory]

# --- 2. Chat Session Management ---

def create_chat_session():
    """Initializes a new Gemini ChatSession with tools enabled."""
    model = genai.GenerativeModel(
        model_name='gemini-1.5-flash',
        tools=tools,
        system_instruction="You are a helpful AI assistant for Tecnvirons. You have access to inventory tools. Use them whenever a user asks about product stock."
    )
    # Start a chat session (maintains history automatically)
    return model.start_chat(enable_automatic_function_calling=True)

# --- 3. Streaming Logic ---

async def stream_chat_response(chat_session, user_input: str, session_id: str, send_json_func):
    """
    Sends user input to Gemini, streams the text response, and handles
    automatic function calling internally via the SDK.
    """
    
    # Send message with streaming enabled
    # Note: enable_automatic_function_calling=True in start_chat handles the 
    # tool execution loop for us, but for streaming, we need to be careful.
    # Currently, automatic_function_calling with stream=True works by yielding 
    # the function call parts, executing them, and then yielding the model's final response.
    
    response_stream = await chat_session.send_message_async(user_input, stream=True)
    
    full_text = ""

    async for chunk in response_stream:
        # Gemini sends chunks. Some might be function call requests (handled internally by SDK if configured),
        # but usually with stream=True + auto function calling, we receive the final text answer chunks
        # AFTER the tool has run.
        
        # However, to visualize the "Tool Usage" in the frontend, we can inspect the chunk.
        # If the SDK abstracts it, we might check the chat history later, but for this demo,
        # we will rely on the text content generated after the tool use.
        
        if chunk.text:
            full_text += chunk.text
            await send_json_func({"type": "token", "content": chunk.text})

    # Log the final model response to Supabase
    if full_text:
        await log_event(session_id, "model", full_text)

    # Check history to log any tool interactions that happened in this turn
    # The last few messages in history will show the tool call and response
    if len(chat_session.history) >= 2:
        last_turn_parts = chat_session.history[-1].parts
        for part in last_turn_parts:
            # If the model called a function, log it
            if hasattr(part, 'function_call') and part.function_call:
                 fn_name = part.function_call.name
                 args = dict(part.function_call.args)
                 await log_event(session_id, "tool_call", f"Function: {fn_name}, Args: {args}")
                 # Notify frontend
                 await send_json_func({"type": "info", "content": f"Used Tool: {fn_name} ({args})"})

async def generate_summary(history):
    """Generates a concise summary using a separate Gemini call."""
    # Convert DB history to a string block
    text_history = "\n".join([f"{entry['role']}: {entry['content']}" for entry in history])
    
    model = genai.GenerativeModel('gemini-1.5-flash')
    prompt = f"Summarize the following customer service conversation concisely in 2 sentences:\n\n{text_history}"
    
    response = await model.generate_content_async(prompt)
    return response.text