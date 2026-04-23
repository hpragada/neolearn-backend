from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv

# Load env (works locally, ignored in Render)
load_dotenv()

# Get API Key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

app = FastAPI()

# Enable CORS (so frontend can connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Groq API URL
URL = "https://api.groq.com/openai/v1/chat/completions"


# Request Models (clean + safe)
class AskRequest(BaseModel):
    subject: str
    question: str


class QuizRequest(BaseModel):
    notes: str


# Function to call Groq
def ask_groq(prompt):
    try:
        if not GROQ_API_KEY:
            return {"error": "❌ API key not set in environment"}

        response = requests.post(
            URL,
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a helpful AI tutor who explains step by step clearly."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7
            },
            timeout=30
        )

        if response.status_code != 200:
            print("❌ GROQ ERROR:", response.text)
            return {"error": response.text}

        return response.json()

    except requests.exceptions.Timeout:
        return {"error": "⏳ Request timed out"}
    except Exception as e:
        return {"error": str(e)}


# Home Route
@app.get("/")
def home():
    return {"message": "NeoLearn AI running 🚀"}


# Ask Route
@app.post("/ask")
def ask(data: AskRequest):
    if not data.question.strip():
        return {"answer": "⚠️ Please enter a question"}

    prompt = f"""
You are a B.Tech expert tutor.
Explain step by step in simple way.

Subject: {data.subject}
Question: {data.question}
"""

    result = ask_groq(prompt)

    if "error" in result:
        return {"answer": f"❌ {result['error']}"}

    try:
        return {
            "answer": result["choices"][0]["message"]["content"].strip()
        }
    except:
        return {"answer": "⚠️ Failed to parse AI response"}


# Quiz Route
@app.post("/quiz")
def quiz(data: QuizRequest):
    if not data.notes.strip():
        return {"quiz": "⚠️ Please enter notes"}

    prompt = f"""
Create 5 multiple choice questions (MCQs) with 4 options each and correct answers from this text:

{data.notes}
"""

    result = ask_groq(prompt)

    if "error" in result:
        return {"quiz": f"❌ {result['error']}"}

    try:
        return {
            "quiz": result["choices"][0]["message"]["content"].strip()
        }
    except:
        return {"quiz": "⚠️ Failed to parse quiz"}