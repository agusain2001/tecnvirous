# Tecnvirons AI Inventory Assistant

A full-stack AI application demonstrating real-time interaction with **Google Gemini**, equipped with **Server-Side Function Calling (Tools)** and comprehensive **Session Management** via **Supabase**.

## 🚀 Features

- **Real-Time Streaming**: Low-latency responses streamed via WebSockets using FastAPI.
- **AI Agent & Tool Use**: Powered by `gemini-1.5-flash`, the agent can autonomously query an internal inventory system (mocked) to answer user questions about stock availability.
- **Session Lifecycle Management**:
  - Automatically tracks session start/end times.
  - Logs every granular event (User messages, Model tokens, Tool executions) to Supabase.
- **Automated Summarization**: When a user disconnects, a background task automatically generates and saves a concise 2-sentence summary of the conversation.
- **Modern Frontend**: A clean, responsive chat interface built with native WebSocket support.

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python), Uvicorn
- **AI / LLM**: Google Gemini API (`google-generativeai`)
- **Database**: Supabase (PostgreSQL)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript

## 📂 Project Structure

```bash
tecnvirons_assignment/
├── app/
│   ├── main.py          # Application entry point, WebSocket handlers & Background tasks
│   ├── llm_service.py   # Gemini configuration, Tool definitions, and Streaming logic
│   ├── database.py      # Supabase CRUD operations for Sessions and Logs
│   └── models.py        # Data models
├── static/
│   └── index.html       # Client-side Chat Interface
├── .env                 # Environment variables
├── requirements.txt     # Python dependencies
└── schema.sql           # Database schema for Supabase tables
```

## ⚡ Quick Start

### 1. Prerequisites
- Python 3.10+
- A Google Cloud Project with Gemini API access.
- A Supabase Project.

### 2. Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd tecnvirons_assignment
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Setup**:
    Create a `.env` file in the root directory:
    ```ini
    SUPABASE_URL="your-supabase-project-url"
    SUPABASE_KEY="your-supabase-anon-key"
    GEMINI_API_KEY="your-google-gemini-api-key"
    ```

### 3. Database Setup

Go to your Supabase SQL Editor and run the contents of `schema.sql` to create the necessary tables:
- `sessions`: Stores session metadata, durations, and summaries.
- `logs`: Stores individual chat messages and tool outputs.

### 4. Running the Application

Start the development server:

```bash
python -m uvicorn app.main:app --reload
```

Access the frontend at: `http://localhost:8000/`

## 🧪 Testing the Agent

1.  Open the chat interface.
2.  Ask a general question: *"Hello, who are you?"*
    - *The agent should stream a text response.*
3.  Test the **Concept of Tools**: *"Do you have any Laptops in stock?"*
    - *The agent will trigger the `check_inventory` tool.*
    - *You will see a "⚡ Used Tool: check_inventory" log in the chat.*
    - *The agent will respond based on the data: "Yes, we have 15 Laptops..."*
4.  Close the tab (Disconnect).
    - *Check your Supabase `sessions` table; the `summary` column will populate shortly.*

## 📄 License
Privately distributed for Tecnvirons Assignment.
