# presenter/app.py
from fastapi import FastAPI, Request
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

app = FastAPI(title="Presenter")

class PresentReq(BaseModel):
    algo_name: str
    big_o: str
    bo_reasons: List[str] = []
    recurrence: str
    rec_big_o: str
    rec_reasons: List[str] = []
    request_id: Optional[str] = None  # new

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.post("/present")
def present(req: PresentReq, request: Request):
    # Build explanations list
    reasons = []
    reasons.extend(req.bo_reasons or [])
    reasons.extend(req.rec_reasons or [])

    html = (
        f"<h2>{req.big_o}</h2>\n"
        f"<h3>{req.algo_name}</h3>\n"
        f"<p><b>Recurrence:</b> {req.recurrence}</p>\n"
        "<ul>\n"
        + "".join(f"<li>{r}</li>\n" for r in reasons)
        + "</ul>"
    )
    md = (
        f"## {req.big_o}\n"
        f"### {req.algo_name}\n"
        f"**Recurrence:** {req.recurrence}\n\n"
        + "".join(f"- {r}\n" for r in reasons)
    )

    # include request_id in meta; elapsed_ms will be added by the gateway on return
    render = {
        "html": html,
        "markdown": md,
        "meta": {"request_id": req.request_id} if req.request_id else {}
    }
    return {"render": render}
