# 🤖 AI Agent Architecture

This document details the design and behavior of the AI Agent implemented in this project.

## Agent Persona
- **Role**: Customer Service & Inventory Specialist for Tecnvirons.
- **Personality**: Helpful, concise, and professional.
- **Model**: `gemini-1.5-flash` (Optimized for low latency and tool usage).

## 🛠️ Tools & Capabilities

The agent is equipped with **Function Calling** capabilities. It does not hallucinate inventory numbers; instead, it is forced to call the defined Python function to retrieve truth.

### 1. `check_inventory(product_name: str)`
- **Description**: Retrieves the real-time stock status of a specific product.
- **Trigger**: The agent automatically invokes this when it detects keywords like "stock", "have", "available", "inventory" in relation to a product.
- **Mock Data**:
    - Laptop: 15
    - Mouse: 42
    - Keyboard: 0 (Out of stock)
    - *Others*: Unknown

## 🔄 Interaction Flow

### 1. User Input Handling
The system uses a WebSocket to maintain a persistent connection.
- **User**: Sends "Do you have mice?"
- **System**: Logs message to `logs` table (Role: `user`).

### 2. Reasoning & Tool Execution (Server-Side)
The `stream_chat_response` functions in `app/llm_service.py` handle the logic:
1.  **Prediction**: Gemini receives the text. It pauses generation to request a tool call: `check_inventory(product_name='mice')`.
2.  **Execution**: The Python backend catches this request, executes the `check_inventory` function, and gets `"Inventory System: Mouse is in stock. Quantity: 42."`.
3.  **Observation**: The tool output is fed back to Gemini.
4.  **Final Response**: Gemini generates the final natural language answer: *"Yes, we have 42 mice in stock."*

### 3. Response Streaming
- The text is streamed token-by-token to the frontend for a responsive feel.
- Tool usage events are sent as special JSON packets (`type: info`) so the user can visually see that the AI "worked" on a task.

### 4. Memory & Summarization
- **Context Window**: The active `ChatSession` object in memory holds the immediate conversation history.
- **Long-term Storage**: Everything is synced to Supabase `logs`.
- **Session End**:
    - Triggered by `WebSocketDisconnect`.
    - A secondary AI call (`generate_summary`) reads the entire session transcript from the DB.
    - It produces a concise summary (e.g., *"User asked about laptop stock. AI confirmed availability."*).
    - This summary is updated in the `sessions` table for analytics usage.

## 📊 Data Schema Relationship

The agent interaction populates two main tables:

1.  **Sessions**
    - `session_id`: Unique UUID
    - `summary`: Generated post-chat
    - `duration_seconds`: Engagement time

2.  **Logs**
    - `role`:
        - `user`: The human input.
        - `model`: The AI text response.
        - `tool_call`: metadata about which tool was used (e.g., `Function: check_inventory`).
