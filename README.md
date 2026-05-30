# Bilal Hussain AI Assistant

A chatbot built with **Chainlit** + **LiteLLM** using **Groq's Llama 3.3 70B** model. Features streaming responses and permanent chat memory.

---

## Features

- **Streaming Responses** — Text appears token-by-token in real-time (typewriter effect)
- **Permanent Chat Memory** — Conversation history saved to `chat_history.json` and loaded on next session
- **Powered by Groq** — Fast inference using Llama 3.3 70B Versatile model
- **Web UI** — Clean chat interface powered by Chainlit

---

## Project Structure

```
D:\chainlitChatbot\
├── main.py              # Main application code
├── pyproject.toml       # Python dependencies
├── .env                 # API keys (not committed to git)
├── .gitignore           # Ignored files
├── chat_history.json    # Saved conversation history
├── chainlit.md          # Welcome screen content
└── .chainlit/
    └── config.toml      # Chainlit UI settings
```

---

## How It Works (Step by Step)

### Step 1: App Starts & API Key Loads
```python
load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")
```
- Reads `.env` file for the Groq API key
- Crashes early with a clear error if key is missing

### Step 2: User Connects (`on_chat_start`)
```python
history = json.load("chat_history.json")  # Load old chats
cl.user_session.set("chat_history", history)
```
- Checks if `chat_history.json` exists
- If yes → loads previous conversation history
- If no → starts with empty history
- Sends a welcome message to the user

### Step 3: User Sends a Message (`on_message`)
```python
history.append({"role": "user", "content": message.content})
response_stream = completion(model="groq/llama-3.3-70b-versatile", stream=True)
```
- Appends user message to history
- Sends full history to Groq API with `stream=True`
- Each token arrives and displays immediately via `msg.stream_token()`
- Full response is collected and appended to history

### Step 4: History Saves After Every Message
```python
with open("chat_history.json", "w") as f:
    json.dump(history, f, indent=2)
```
- After each response, history is written to `chat_history.json`
- This ensures no data is lost even if the app crashes

### Step 5: User Disconnects (`on_chat_end`)
```python
with open("chat_history.json", "w") as f:
    json.dump(history, f, indent=2)
```
- Final save of chat history when session ends
- Acts as a safety net in case Step 4 missed anything

### Step 6: Error Handling
```python
except Exception as e:
    history.pop()  # Remove user message if API failed
```
- If the API call fails, the user's message is removed from history
- Prevents broken conversation state (user message with no reply)

---

## Setup (Step by Step)

### Step 1: Clone the Project
```bash
git clone <your-repo-url>
cd chainlitChatbot
```

### Step 2: Install Dependencies
```bash
uv sync
```
This installs: `chainlit`, `litellm`, `python-dotenv`, `uvicorn`

### Step 3: Get a Groq API Key
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up / Log in
3. Create an API key (starts with `gsk_`)

### Step 4: Create `.env` File
Create a `.env` file in the project root:
```
GROQ_API_KEY=gsk_your_key_here
```

### Step 5: Run the App
```bash
uv run chainlit run main.py
```
App will be available at `http://localhost:8000`

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| chainlit | >=2.5.5 | Web UI framework for LLM chat |
| litellm | >=1.71.2 | Unified LLM API wrapper |
| python-dotenv | >=1.1.0 | Load `.env` file |
| uvicorn | >=0.34.2 | ASGI server |

---

## Chat History Format

History is stored as a JSON array of messages:
```json
[
  {"role": "user", "content": "Hello"},
  {"role": "assistant", "content": "Hi! How can I help you?"}
]
```

To clear history, delete `chat_history.json` or replace it with `[]`.
