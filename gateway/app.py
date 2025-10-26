# gateway/app.py
import uuid, time, httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, conint

app = FastAPI(title="Gateway")

class Recurrence(BaseModel):
    a: conint(ge=1)
    b: conint(ge=2)
    f: str = Field(min_length=1)

class AnalyzeReq(BaseModel):
    algo_name: str = Field(min_length=1)
    code: str = Field(min_length=1)
    recur: Recurrence

TIMEOUT_SECS = 3.0

@app.get("/healthz")
def healthz():
    return {"status":"ok"}

@app.post("/analyze")
async def analyze(req: AnalyzeReq):
    request_id = str(uuid.uuid4())
    t0 = time.perf_counter()

    headers = {"X-Request-ID": request_id}
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECS) as client:
            # big_o
            bo_resp = await client.post(
                "http://big_o:8090/infer",
                json={"algo_name": req.algo_name, "code": req.code},
                headers=headers,
            )
            bo_resp.raise_for_status()
            bo = bo_resp.json()

            # recurrence
            rec_resp = await client.post(
                "http://recurrence:8091/solve",
                json={"a": req.recur.a, "b": req.recur.b, "f": req.recur.f},
                headers=headers,
            )
            rec_resp.raise_for_status()
            rec = rec_resp.json()

            # presenter
            pr_resp = await client.post(
                "http://presenter:8092/present",
                json={
                    "algo_name": req.algo_name,
                    "big_o": bo.get("big_o"),
                    "bo_reasons": bo.get("reasoning", []),
                    "recurrence": rec.get("recurrence"),
                    "rec_big_o": rec.get("big_o"),
                    "rec_reasons": rec.get("reasoning", []),
                    # pass request_id down so it can be echoed in meta
                    "request_id": request_id
                },
                headers=headers,
            )
            pr_resp.raise_for_status()
            rendered = pr_resp.json()

    except httpx.TimeoutException:
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        print(f"[{request_id}] timeout after {elapsed_ms}ms")
        raise HTTPException(status_code=502, detail="One or more backends timed out.")
    except httpx.HTTPStatusError as e:
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        print(f"[{request_id}] backend error: {e.response.status_code} after {elapsed_ms}ms")
        raise HTTPException(status_code=502, detail="Backend returned an error.")
    except Exception as e:
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        print(f"[{request_id}] unexpected error: {e} after {elapsed_ms}ms")
        raise HTTPException(status_code=500, detail="Unexpected gateway error.")

    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    print(f"[{request_id}] OK elapsed_ms={elapsed_ms}")

    # Add meta (request_id + elapsed_ms) to the final response
    render = rendered.get("render", {})
    meta = render.get("meta", {})
    meta.update({"request_id": request_id, "elapsed_ms": elapsed_ms})
    render["meta"] = meta

    return {
        "big_o": bo.get("big_o"),
        "recurrence": rec.get("recurrence"),
        "rec_big_o": rec.get("big_o"),
        "explanations": (bo.get("reasoning", []) + rec.get("reasoning", [])),
        "render": render,
        "request_id": request_id  # also at top-level for convenience
    }
