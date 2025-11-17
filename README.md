# 📚 Study Abroad Assistant – Backend

AI-powered backend for the Study Abroad Assistant Chatbot, helping students get accurate, document-grounded information about studying in the USA, UK, Canada, and Australia.

<div align="center">

[![Live Demo](https://img.shields.io/badge/demo-live-success)](https://study-abroad-assistant-chatbot.vercel.app/)
[![Frontend Repo](https://img.shields.io/badge/frontend-repo-blue)](https://github.com/shubhamthakur-2504/study-abroad-assistant-chatbot-frontend)
[![Backend Repo](https://img.shields.io/badge/backend-repo-orange)](https://github.com/shubhamthakur-2504/study-abroad-assistant-chatbot-backend)

</div>

---

## 🚀 Overview

This backend powers an intelligent chatbot designed to provide accurate, document-grounded responses to students seeking information about studying abroad. The system ensures all AI responses are strictly based on uploaded PDF documents, eliminating hallucinations and providing reliable information.

### Key Features

- 🔐 **User Authentication** – Secure JWT-based access and refresh token system
- 📄 **PDF Upload & Processing** – Automated document ingestion and indexing
- 🔍 **Semantic Search** – Powered by Qdrant vector database
- 🧠 **RAG Pipeline** – Retrieval-Augmented Generation using LangChain + Gemini
- 💬 **Chat History** – Persistent conversation storage and retrieval
- 🗄️ **PostgreSQL Database** – Robust data management
- ⚙️ **Background Workers** – Asynchronous document processing

---

## 🛠️ Tech Stack

### Backend
- **FastAPI** – High-performance Python web framework
- **PostgreSQL** – Relational database (hosted on Render)
- **Qdrant** – Vector database for semantic search
- **LangChain** – RAG orchestration framework
- **Gemini AI** – Google's generative AI model
- **Argon2** – Secure password hashing
- **JWT** – Token-based authentication
- **PyMuPDF** – PDF text extraction

### Frontend
- **Next.js** – React framework
- **Tailwind CSS** – Utility-first styling

---

## 📂 Project Structure

```
study-abroad-assistant-backend/
│
├── apps/
│   ├── main.py                 # Application entry point
│   ├── api/
│   │   ├── auth.py            # Authentication endpoints
│   │   ├── documents.py       # Document upload/management
│   │   └── chat.py            # Chat interaction endpoints
│   ├── core/
│   │   ├── config.py          # Configuration management
│   │   └── security.py        # Security utilities
│   ├── db/
│   │   ├── session.py         # Database session handling
│   │   └── base.py            # Base database models
│   ├── models/                 # SQLAlchemy models
│   ├── schemas/                # Pydantic schemas
│   └── services/
│       ├── rag.py             # RAG implementation
│       └── ingestion.py       # Document processing
│
├── uploads/                    # PDF storage directory
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
└── README.md
```

---

## 🔧 Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Frontend Configuration
CLIENT_FRONTEND_URL=http://localhost:3000

# Database
DATABASE_URL=postgresql://user:password@host:port/database

# JWT Authentication
ACCESS_SECRET_KEY=your-access-token-secret-key
REFRESH_SECRET_KEY=your-refresh-token-secret-key

# Google Gemini AI
GEMINI_API_KEY=your-gemini-api-key

# Qdrant Vector Database
QDRANT_URL=https://your-qdrant-instance.cloud
QDRANT_API_KEY=your-qdrant-api-key

# LangChain (Optional)
LANGCHAIN_API_KEY=your-langchain-api-key
LANGCHAIN_PROJECT=study-abroad-assistant
```

---

## 📄 Core Features

### 🔐 Authentication System

- **Email & Password** registration and login
- **JWT Access Tokens** – Short-lived for API requests
- **JWT Refresh Tokens** – Long-lived for token renewal
- **Secure Password Hashing** – Using Argon2 algorithm
- **Protected Routes** – Middleware-based authentication

### 📄 PDF Upload & Ingestion Pipeline

When a PDF is uploaded, the system:

1. **Saves** the file to disk
2. **Extracts** text content using PyMuPDF
3. **Chunks** text into 500-1000 token segments
4. **Generates** embeddings using Gemini/OpenAI
5. **Indexes** into Qdrant with metadata:
   - Country (USA, UK, Canada, Australia)
   - Page number
   - Document name
   - Uploader ID

This enables fast and accurate semantic retrieval.

### 🧠 RAG Chat Pipeline

The chat endpoint implements a sophisticated RAG workflow:

1. **Retrieves** top-k relevant document chunks from Qdrant
2. **Reranks** results using MMR (Maximal Marginal Relevance)
3. **Constructs** prompt with retrieved context
4. **Queries** LLM with strict grounding instructions
5. **Returns** answer with source citations
6. **Stores** conversation in PostgreSQL

**Important:** The model never generates answers from general knowledge—only from uploaded PDFs.

### 💬 Chat History Management

- Per-user conversation logs stored in PostgreSQL
- Users can review:
  - Previous questions
  - AI-generated answers
  - Source documents used
  - Timestamps and metadata

---

## 🏃 Getting Started

### Prerequisites

- Python 3.9+
- PostgreSQL database
- Qdrant instance (cloud or local)
- Gemini API key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/shubhamthakur-2504/study-abroad-assistant-chatbot-backend.git
   cd study-abroad-assistant-chatbot-backend
   ```

2. **Create virtual environment**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # Mac/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   - Copy `.env.example` to `.env` (if available)
   - Fill in all required environment variables

5. **Run the application**
   ```bash
   uvicorn apps.main:app --reload
   ```

6. **Access the API**
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

---

## 🔗 API Endpoints

### Authentication
- `POST /api/auth/register` – User registration
- `POST /api/auth/login` – User login
- `POST /api/auth/refresh` – Refresh access token
- `POST /api/auth/logout` – User logout

### Documents
- `POST /api/documents/upload` – Upload PDF
- `GET /api/documents` – List user documents

### Chat
- `POST /api/query` – Send message and get AI response
- `POST /api/query/{chat_id}` – Continue chat
- `GET /api/chat/history` – Retrieve chat history

---

## 🎥 Demo

**Live Frontend Application:**  
[https://study-abroad-assistant-chatbot.vercel.app/](https://study-abroad-assistant-chatbot.vercel.app/)

---

## 👨‍💻 Author

**Shubham Thakur**

- GitHub: [@shubhamthakur-2504](https://github.com/shubhamthakur-2504)
- Frontend Repository: [study-abroad-assistant-chatbot-frontend](https://github.com/shubhamthakur-2504/study-abroad-assistant-chatbot-frontend)
- Backend Repository: [study-abroad-assistant-chatbot-backend](https://github.com/shubhamthakur-2504/study-abroad-assistant-chatbot-backend)

---

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- LangChain for RAG orchestration
- Qdrant for vector search capabilities
- Google for Gemini AI

---