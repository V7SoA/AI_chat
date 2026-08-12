import os
import shutil
import json
import numpy as np

from sentence_transformers import SentenceTransformer
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, BackgroundTasks
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq

#Load env var
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the .env file")


#FastAPI app
app = FastAPI(
    title="AI Chat Workspace",
    description="Full-Stack AI Chat API using FastAPI and Groq",
    version="1.0.0"
)

#CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501"
        ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#GroqClient
client = Groq(api_key=GROQ_API_KEY)

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

EMBEDDINGS_FILE = "document_embeddings.json"

SYSTEM_PROMPT = """
You are a helpful AI assistant.
Answer clearly and accurately.
Keep responses concise unless the user asks for more detail.
"""

conversation_history = []

MAX_MESSAGES = 10

#Route model
class Question(BaseModel):
    question: str

#Home
@app.get("/")
def home():
    return {
        "message": "AI Chat Workspace API is running"
    }

# Chat
@app.post("/chat")
def chat(data: Question):

    conversation_history.append({
        "role": "user",
        "content": data.question
    })

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    messages.extend(conversation_history[-MAX_MESSAGES:])

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages
    )

    answer = response.choices[0].message.content

    conversation_history.append({
        "role": "assistant",
        "content": answer
    })

    # Keep memory under control
    if len(conversation_history) > MAX_MESSAGES:
        del conversation_history[:-MAX_MESSAGES]

    return {
        "answer": answer
    }


def generate_embedding(file_path: str):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            text = file.read()

        if not text.strip():
            print(f"File is empty: {file_path}")
            return

        # Simple chunking
        chunk_size = 500
        chunks = [
            text[i:i + chunk_size]
            for i in range(0, len(text), chunk_size)
        ]

        documents = []

        for chunk in chunks:

            embedding = embedding_model.encode(
                chunk
            ).tolist()

            documents.append({
                "text": chunk,
                "embedding": embedding,
                "source": os.path.basename(file_path)
            })

        # Load existing embeddings if available
        if os.path.exists(EMBEDDINGS_FILE):

            with open(
                EMBEDDINGS_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                stored_documents = json.load(file)

        else:
            stored_documents = []

        # Add new document chunks
        stored_documents.extend(documents)

        # Save everything
        with open(
            EMBEDDINGS_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                stored_documents,
                file
            )

        print(
            f"Embedding generated for: {file_path}"
        )

        print(
            f"Chunks stored: {len(chunks)}"
        )

        print(
            f"Embedding dimensions: "
            f"{len(documents[0]['embedding'])}"
        )

    except Exception as e:

        print(
            f"Embedding generation failed: {e}"
        )

@app.post("/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    upload_dir = "uploads"

    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    background_tasks.add_task(
        generate_embedding,
        file_path
    )

    return {
        "message": "File uploaded successfully",
        "filename": file.filename,
        "status": "embedding job started"
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            question = await websocket.receive_text()

            conversation_history.append({
                "role": "user",
                "content": question
            })

            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            ]

            messages.extend(
                conversation_history[-MAX_MESSAGES:]
            )

            stream = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                stream=True
            )

            complete_response = ""

            for chunk in stream:
                token = chunk.choices[0].delta.content

                if token:
                    complete_response += token
                    await websocket.send_text(token)

            conversation_history.append({
                "role": "assistant",
                "content": complete_response
            })

            if len(conversation_history) > MAX_MESSAGES:
                del conversation_history[:-MAX_MESSAGES]

    except WebSocketDisconnect:
        print("WebSocket client disconnected")