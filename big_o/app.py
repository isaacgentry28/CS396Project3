from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Big-O Inference")

class InferReq(BaseModel):
    code: str = ""
    algo_name: str = ""

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.post("/infer")
def infer(req: InferReq):
    code = (req.code or "").lower()

    # VERY simple heuristics just to get the stack running
    if code.count("for") >= 2 or ("for" in code and "while" in code):
        bo = "O(n^2)"; why = ["Detected nested loops"]
    elif "mergesort" in code or "merge sort" in code or "divide" in code:
        bo = "O(n log n)"; why = ["Divide-and-conquer with linear combine"]
    elif "binary" in code or "mid =" in code:
        bo = "O(log n)"; why = ["Binary search pattern"]
    elif "for" in code or "while" in code:
        bo = "O(n)"; why = ["Single linear loop"]
    else:
        bo = "O(1)"; why = ["Default constant-time fallback"]

    return {"big_o": bo, "reasoning": why}
