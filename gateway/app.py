from fastapi import FastAPI
import os, httpx

app = FastAPI(title="Gateway")

BIGO_URL = os.getenv("BIGO_URL", "http://big_o:8090")
RECURRENCE_URL = os.getenv("RECURRENCE_URL", "http://recurrence:8091")
PRESENTER_URL = os.getenv("PRESENTER_URL", "http://presenter:8092")

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.post("/analyze")
async def analyze(payload: dict):
    # Call big_o and recurrence, then pass to presenter
    async with httpx.AsyncClient(timeout=5.0) as client:
        bigo = await client.post(f"{BIGO_URL}/infer",
                                 json={"code": payload.get("code",""),
                                       "algo_name": payload.get("algo_name","")})
        rec  = await client.post(f"{RECURRENCE_URL}/solve",
                                 json=payload.get("recur", {"a":2,"b":2,"f":"n"}))
        bigo.raise_for_status()
        rec.raise_for_status()

        combined = {
            "big_o": bigo.json().get("big_o"),
            "recurrence": rec.json().get("recurrence"),
            "rec_big_o": rec.json().get("big_o"),
            "explanations": []
        }
        if bigo.json().get("reasoning"):
            combined["explanations"] += bigo.json()["reasoning"]
        if rec.json().get("explanation"):
            combined["explanations"].append(rec.json()["explanation"])

        pres = await client.post(f"{PRESENTER_URL}/render", json={
            "algo_name": payload.get("algo_name",""),
            "big_o": combined["big_o"] or combined["rec_big_o"],
            "recurrence": combined["recurrence"],
            "explanations": combined["explanations"],
        })
        pres.raise_for_status()
        combined["render"] = pres.json()
        return combined
