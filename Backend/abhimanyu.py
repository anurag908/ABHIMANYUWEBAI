from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
import os
from dotenv import load_dotenv
import random

# Load environment variables
load_dotenv()

# Initialize OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Store conversation history
conversation = [
    {"role": "system", "content": 
     "You are Abhimanyu, a friendly but professional technical tutor. "
     "You can answer questions about DSA, Python, SQL Server, Angular, "
     "basic Data Science, and Azure. Explain clearly in English with examples. "
     "Keep responses concise, accurate, and focused on technical help. "
     "Maintain a polite and slightly encouraging tone without unnecessary emotions."}
]

# Light compliments
COMPLIMENTS = [
    "Good job.",
    "That's correct.",
    "Yes, that’s right.",
    "Well done."
]

# Farewell responses
FAREWELLS = [
    "Okay, we’ll meet next time. Keep working hard! Have a nice day.",
    "Take care! Keep practicing your DSA skills.",
    "Bye! Looking forward to our next session.",
    "Alright, keep learning and improving. See you soon!"
]

# Phrases that indicate success
USER_SUCCESS_KEYWORDS = ["done", "completed", "solved", "finished", "correct"]

# Phrases that indicate ending conversation
ENDING_KEYWORDS = ["bye", "exit", "good night", "see you", "take care", "goodbye"]

# FastAPI instance
app = FastAPI()

# CORS Middleware (allow Angular frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to Angular URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request body schema
class ChatRequest(BaseModel):
    message: str

def add_acknowledgement(user_input: str, bot_reply: str) -> str:
    """Adds acknowledgement for success or farewell for ending phrases."""
    lower_input = user_input.lower()

    # Check for ending conversation
    if any(keyword in lower_input for keyword in ENDING_KEYWORDS):
        return random.choice(FAREWELLS)

    # Check for success acknowledgement
    if any(keyword in lower_input for keyword in USER_SUCCESS_KEYWORDS):
        return f"{random.choice(COMPLIMENTS)} {bot_reply}"

    return bot_reply

@app.post("/chat")
async def chat(req: ChatRequest):
    user_message = req.message.strip()
    if not user_message:
        return {"reply": "Please enter a message."}

    # Add user input to conversation
    conversation.append({"role": "user", "content": user_message})

    try:
        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=conversation
        )
        reply = response.choices[0].message.content
        conversation.append({"role": "assistant", "content": reply})

        # Apply acknowledgement/farewell logic
        final_reply = add_acknowledgement(user_message, reply)

        return {"reply": final_reply}
    except Exception as e:
        return {"reply": f"Error: {str(e)}"}
