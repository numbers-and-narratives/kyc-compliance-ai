# main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sql_agent import query_database

app = FastAPI(title="KYC Compliance AI")

# Allow all origins for now (we will secure this later)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define the shape of the data we expect to receive
class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    question: str
    answer: str

@app.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    # Call the AI agent
    result = query_database(payload.question)
    
    if result["error"]:
        raise HTTPException(status_code=500, detail=result["error"])
        
    return {
        "question": payload.question,
        "answer": result["answer"]
    }