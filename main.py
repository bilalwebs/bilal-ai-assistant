import os
from dotenv import load_dotenv
import chainlit as cl
from litellm import completion
import json

# Load the environment variables from the .env file
load_dotenv()

# ─── 1. GROQ API KEY LOAD KAREIN ─────────────────────────────────────
groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError("GROQ_API_KEY is not set. Please ensure it is defined in your .env file.")
# ───────────────────────────────────────────────────────────────────

@cl.on_chat_start
async def start():
    """Set up the chat session when a user connects."""
    history = []
    if os.path.exists("chat_history.json"):
        try:
            with open("chat_history.json", "r") as f:
                history = json.load(f)
            print("Purani chat history successfully load ho gayi hai!")
        except Exception as e:
            print(f"JSON load karne mein error aya: {e}")
            history = []
            
    cl.user_session.set("chat_history", history)
    await cl.Message(content="Welcome to the Bilal Hussain AI Assistant (Powered by Groq)! How can I help you today?").send()

@cl.on_message
async def main(message: cl.Message):
    """Process incoming messages and generate responses."""
    msg = cl.Message(content="")
    await msg.send()

    history = cl.user_session.get("chat_history") or []
    history.append({"role": "user", "content": message.content})

    try:
        # ─── STREAMING RESPONSE ──────────────────────────────────────
        response_stream = completion(
            model="groq/llama-3.3-70b-versatile",
            api_key=groq_api_key,
            messages=history,
            stream=True
        )

        full_response = ""
        for chunk in response_stream:
            delta = chunk.choices[0].delta.content or ""
            full_response += delta
            await msg.stream_token(delta)

        msg.content = full_response
        await msg.update()
        # ─────────────────────────────────────────────────────────────

        history.append({"role": "assistant", "content": full_response})
        cl.user_session.set("chat_history", history)

        # Instant save — no wait for chat_end
        with open("chat_history.json", "w") as f:
            json.dump(history, f, indent=2)

        print(f"User: {message.content}")
        print(f"Assistant: {full_response}")

    except Exception as e:
        msg.content = f"Error: {str(e)}"
        await msg.update()
        history.pop()
        cl.user_session.set("chat_history", history)
        print(f"Error: {str(e)}")


@cl.on_chat_end
async def on_chat_end():
    history = cl.user_session.get("chat_history") or []
    with open("chat_history.json", "w") as f:
        json.dump(history, f, indent=2)
    print("Chat history saved.")