# 🏦 KYC Compliance AI Assistant

A production-grade GenAI application that enables compliance officers to query KYC/AML databases using natural language.

## 🚀 Features
- **Natural Language to SQL**: Ask questions in plain English, get instant answers
- **Real-time Database Queries**: Powered by PostgreSQL
- **Enterprise-Grade AI**: Uses Groq's Llama 3.3 70B for accurate SQL generation
- **Professional UI**: Clean React-based chat interface
- **Audit Trail**: View exact SQL queries generated for compliance verification

## 🛠️ Tech Stack
- **Backend**: FastAPI, LangChain, SQLAlchemy
- **AI/LLM**: Groq (Llama 3.3 70B)
- **Database**: PostgreSQL
- **Frontend**: React + Vite

## 🏃 Quick Start
1. Install backend dependencies: `pip install fastapi uvicorn langchain langchain-groq sqlalchemy psycopg2-binary python-dotenv`
2. Configure `.env` file with your database credentials and Groq API key
3. Run backend: `uvicorn main:app`
4. Install frontend dependencies: `cd frontend && npm install`
5. Run frontend: `npm run dev`
6. Open http://localhost:5173