import os
import json
import httpx
from google import genai
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/medicines", tags=["Medicines"])

OPENFDA_BASE = "https://api.fda.gov/drug"


def _get_client():
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class MedicineRequest(BaseModel):
    symptoms: str


@router.post("/suggest")
async def suggest_medicines(req: MedicineRequest):
    """
    User describes symptoms → Gemini suggests OTC medicines →
    enrich with OpenFDA data → return 2-3 day course.
    """
    try:
        client = _get_client()
        prompt = (
            "You are ArogyaAI. Given the following symptoms, suggest 2-3 common OTC medicines "
            "with a short 2-3 day course plan.\n"
            "Respond ONLY with valid JSON in this exact format (no markdown, no code fences):\n"
            '{"medicines": [{"name": "...", "dosage": "...", "duration": "2-3 days", "note": "..."}]}\n\n'
            f"Symptoms: {req.symptoms}"
        )
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        raw = response.text.strip()
        # Strip markdown code fences if model adds them anyway
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        suggestions = json.loads(raw.strip())

        enriched = []
        async with httpx.AsyncClient(timeout=10) as http:
            for med in suggestions.get("medicines", []):
                fda_data = await _fetch_fda_label(http, med["name"])
                enriched.append({**med, "fda_info": fda_data})

        return {
            "symptoms": req.symptoms,
            "recommendations": enriched,
            "disclaimer": "This is for informational purposes only. Always consult a licensed doctor.",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_drug(drug_name: str):
    """Search OpenFDA for drug label information."""
    async with httpx.AsyncClient(timeout=10) as http:
        data = await _fetch_fda_label(http, drug_name)
    if not data:
        raise HTTPException(status_code=404, detail="Drug not found in FDA database")
    return data


async def _fetch_fda_label(http: httpx.AsyncClient, drug_name: str) -> dict:
    try:
        resp = await http.get(
            f"{OPENFDA_BASE}/label.json",
            params={"search": f'openfda.brand_name:"{drug_name}"', "limit": 1},
        )
        if resp.status_code == 200:
            results = resp.json().get("results", [])
            if results:
                r = results[0]
                return {
                    "brand_name": r.get("openfda", {}).get("brand_name", [drug_name])[0],
                    "purpose": r.get("purpose", ["N/A"])[0] if r.get("purpose") else "N/A",
                    "warnings": r.get("warnings", ["N/A"])[0] if r.get("warnings") else "N/A",
                    "dosage_and_administration": (
                        r.get("dosage_and_administration", ["N/A"])[0]
                        if r.get("dosage_and_administration")
                        else "N/A"
                    ),
                }
    except Exception:
        pass
    return {"brand_name": drug_name, "note": "FDA data not available"}
