# Healthcare RAG Chatbot

<img width="1849" height="958" alt="Screenshot 2026-02-03 185933" src="https://github.com/user-attachments/assets/b843a31c-fffb-4ebb-a74a-2a8be1388624" />

A medical assistant chatbot with Role-Based Access Control (RBAC) and Retrieval-Augmented Generation (RAG).

## Features

- **Role-Based Access Control**: Different access for admin, doctor, nurse, patient
- **Document Upload**: Admins can upload medical documents for specific roles
- **RAG Chat Interface**: Ask medical questions based on uploaded documents
- **Secure Authentication**: User login/signup with password protection

## Tech Stack

- **Backend**: FastAPI, Python, MongoDB, Pinecone
- **Frontend**: Streamlit
- **AI/ML**: LangChain, HuggingFace embeddings, Groq LLM
- **Database**: MongoDB Atlas, Pinecone vector database

## Installation

### Backend (Server)

cd server
pip install -r requirements.txt
uvicorn main:app --reload

### Frontend (Client)


cd client
pip install -r requirements.txt
streamlit run main.py
