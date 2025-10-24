from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx, os


app = FastAPI()
BIGO_URL = os.getenv("BIGO_URL")
REC_URL= os.getenv("RECURRENCE_URL")
PRES_URL = os.getenv("PRESENTER_URL")

class Req(BaseModel):
    language : str
    code: str
    entry_function: str | None = None 

@app.post("/analyze")
async def analyzer(r: Req):
    async with httpx.AsyncClient(timeout=4.0) as client:
        bo = await client.post(f"{BIGO_URL}/infer", json=r.model_dump())
        if bo.status_code != 200:
            raise HTTPException(400, detail = bo.json())
        bo_json = bo.json()
        rec = None

        if bo_json.get("model", {}).get("recurrence"):