import os
import base64
import io
import PIL.Image
from google import genai
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..rag.chains import get_reports_chain

router = APIRouter(prefix="/reports", tags=["Reports"])


def _get_client():
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class ChatRequest(BaseModel):
    query: str


class ImageRequest(BaseModel):
    query: str
    image_base64: str


@router.post("/chat")
async def reports_chat(req: ChatRequest):
    try:
        chain = get_reports_chain()
        answer = chain.invoke(req.query)
        return {"answer": answer}
    except Exception as e:
        msg = str(e)
        if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
            raise HTTPException(status_code=429, detail="Gemini API quota exceeded. Please wait a minute and try again.")
        raise HTTPException(status_code=500, detail=msg)


@router.post("/analyze-image")
async def analyze_report_image(req: ImageRequest):
    """Analyze a prescription/report image using Gemini vision."""
    try:
        client = _get_client()
        image_bytes = base64.b64decode(req.image_base64)
        img = PIL.Image.open(io.BytesIO(image_bytes))
        prompt = (
            f"You are ArogyaAI. Analyze this medical report or prescription image and answer: {req.query}\n"
            "Explain in simple language what the report says, what the medicines are for, "
            "and what the patient should know. Be clear and empathetic."
        )
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt, img],
        )
        return {"answer": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
