import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..rag.chains import get_symptoms_chain

router = APIRouter(prefix="/symptoms", tags=["Symptoms"])


class ChatRequest(BaseModel):
    query: str


@router.post("/chat")
async def symptoms_chat(req: ChatRequest):
    try:
        chain = get_symptoms_chain()
        answer = chain.invoke(req.query)
        return {"answer": answer}
    except Exception as e:
        msg = str(e)
        if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
            raise HTTPException(status_code=429, detail="Gemini API quota exceeded. Please wait a minute and try again.")
        raise HTTPException(status_code=500, detail=msg)
