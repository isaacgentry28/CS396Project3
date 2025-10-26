from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import math, re

app = FastAPI(title="Recurrence Solver")

class SolveRequest(BaseModel):
    a: int = Field(..., ge=1)
    b: int = Field(..., ge=2)
    f: str
    n0: int = 1

LOG_RE = re.compile(r"log\^?(\d+)?\s*n", re.I)

def parse_f(expr: str):
    s = re.sub(r"\s+", " ", (expr or "").strip().lower())
    k, p = 0.0, 0
    if "n^" in s:
        m = re.search(r"n\^(\d+(\.\d+)?)", s)
        if m: k = float(m.group(1))
    elif re.search(r"\bn\b", s):
        k = 1.0
    m = LOG_RE.search(s)
    if m: p = int(m.group(1) or 1)
    if s in {"1", "c", "const", "constant"}:
        k, p = 0.0, 0
    return k, p

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.post("/solve")
def solve(req: SolveRequest):
    if req.a < 1 or req.b < 2:
        raise HTTPException(status_code=400, detail="Require a ≥ 1 and b ≥ 2.")

    k, p = parse_f(req.f)
    logba = math.log(req.a, req.b)
    eps = 1e-9

    rec = f"T(n) = {req.a}*T(n/{req.b}) + " + (f"n^{k:g}" if k != 0 else "1")
    if p > 0:
        rec += f" (log n)^{p}"

    if k < logba - eps:
        case = "Master Theorem Case 1"
        big_o = f"O(n^{logba:g})"
        explanation = (
            f"f(n) ≈ n^{k:g}(log n)^{p} grows slower than n^{logba:g}. "
            f"So T(n) = Θ(n^{logba:g})."
        )
    elif k > logba + eps:
        case = "Master Theorem Case 3"
        big_o = f"O(n^{k:g}(log n)^{p})"
        explanation = (
            f"f(n) ≈ n^{k:g}(log n)^{p} dominates n^{logba:g}. "
            f"Assuming regularity, T(n) = Θ(f(n))."
        )
    else:
        case = "Master Theorem Case 2"
        big_o = f"O(n^{logba:g} (log n)^{p+1})"
        explanation = (
            f"f(n) ≈ n^{logba:g}(log n)^{p}. "
            f"Therefore T(n) = Θ(n^{logba:g}(log n)^{p+1})."
        )

    return {"recurrence": rec, "big_o": big_o, "case": case, "explanation": explanation}
