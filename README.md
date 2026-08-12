# Full-Stack AI Chat API

A full-stack AI chat application built with FastAPI and Streamlit. The application uses Groq for AI responses and WebSockets for real-time response streaming. It also supports conversation memory, document uploads, asynchronous embedding generation, CORS, and secure environment-variable management.

## Overview

This project was developed as part of the W4 L2 FastAPI Advanced Features learning task.

The project combines multiple FastAPI concepts into a single application:

- WebSocket communication for real-time AI response streaming
- BackgroundTasks for asynchronous document processing
- File upload handling
- CORS configuration
- Environment variable management using python-dotenv
- Pydantic request validation
- AI integration using the Groq API
- Text embeddings using Sentence Transformers

The frontend is built with Streamlit and communicates with the FastAPI backend.

## Architecture

```text
                    Streamlit Frontend
                           |
              +------------+------------+
              |                         |
          WebSocket                 File Upload
              |                         |
              v                         v
         FastAPI Backend           POST /upload
              |                         |
              v                    Save Document
            Groq API                    |
              |                    BackgroundTasks
              |                         |
              v                         v
       Streaming Response       Text Processing
              |                         |
              v                    Text Chunks
         Streamlit UI                  |
                                   Embedding Model
                                         |
                                         v
                              document_embeddings.json
Features
1. AI Chat

Users can communicate with the AI through the Streamlit interface.

The backend uses the Groq API to generate responses.

2. Real-Time Response Streaming

The application uses WebSockets to stream AI responses as they are generated.

3. Instead of waiting for the complete response, the frontend receives and displays the response progressively.

4. Conversation Memory

The application maintains recent conversation history using an in-memory Python list.

When a new message is sent, the recent conversation history is included as context for the Groq model.

5. File Upload

Users can upload documents through the Streamlit interface.

This allows the chatbot to maintain context across multiple messages.

The current implementation uses application-level memory, so the conversation history is reset when the backend server restarts.

6. Background Document Processing

After a document is uploaded, FastAPI uses BackgroundTasks to process the document asynchronously.

The processing pipeline is:

Uploaded File
     |
     v
BackgroundTasks
     |
     v
Read Text
     |
     v
Split into Chunks
     |
     v
Generate Embeddings
     |
     v
Store Embeddings

. Text Embeddings

The project uses the all-MiniLM-L6-v2 model from Sentence Transformers.

Each text chunk is converted into a numerical vector representation called an embedding.

The generated embeddings are stored together with their corresponding text and source filename in:

document_embeddings.json

The current project demonstrates embedding generation and storage. The embeddings are not yet connected to document retrieval or RAG-based question answering.

8. CORS

FastAPI's CORS middleware allows the Streamlit frontend to communicate with the backend.

9. Secure API Key Management

The Groq API key is stored in a .env file rather than directly inside the source code.

The .env file should never be committed to GitHub.

Technologies Used
Technology	    Purpose
Python	        Application development
FastAPI	        Backend API
Uvicorn	        ASGI server
Streamlit	      Frontend interface
WebSockets	    Real-time communication
Groq	          LLM inference
Pydantic	      Request validation
python-dotenv	  Environment variable management
all-MiniLM-L6-v2	Embedding model
JSON	          Local embedding storage
CORS	          Frontend-backend communication
Git	            Version control

Project Structure
mini_chat/
│
├── main.py
├── app.py
├── .env
├── .gitignore
├── uploads/
│
└── document_embeddings.json

main.py

Contains the FastAPI backend, including:

API configuration
Groq integration
Chat endpoint
WebSocket endpoint
File upload endpoint
Conversation memory
Background embedding processing
CORS configuration
app.py

Contains the Streamlit frontend, including:

Chat interface
WebSocket communication
Streaming response display
File upload interface
.env

Stores sensitive configuration such as the Groq API key.

This file should not be committed to version control.

uploads/

Stores uploaded documents locally.

document_embeddings.json

Stores generated text chunks, embeddings, and source filenames.

Setup
1. Clone the repository
git clone <repository-url>
cd mini_chat

2. Create a virtual environment
Windows:
python -m venv mye
mye\Scripts\activate

3. Install dependencies
pip install fastapi uvicorn streamlit groq python-dotenv sentence-transformers python-multipart

4. Create the .env file
Create a file named:
.env
Add:
GROQ_API_KEY=your_groq_api_key

5. Start the FastAPI backend
uvicorn main:app --reload

The backend will run at:
http://127.0.0.1:8000

6. Start the Streamlit frontend
Open another terminal and run:
streamlit run app.py

The Streamlit application will normally run at:
http://localhost:8501
