from fastapi import FastAPI
from pydantic import BaseModel
from jinja2 import Template

app = FastAPI(title="Presenter")

class RenderReq(BaseModel):
    algo_name: str = ""
    big_o: str
    recurrence: str | None = None
    explanations: list[str] = []

@app.get("/healthz")
def healthz():
    return {"status":"ok"}

TPL = Template("""
<h2>{{ big_o }}</h2>
{% if algo_name %}<h3>{{ algo_name }}</h3>{% endif %}
{% if recurrence %}<p><b>Recurrence:</b> {{ recurrence }}</p>{% endif %}
<ul>
{% for e in explanations %}
  <li>{{ e }}</li>
{% endfor %}
</ul>
""".strip())

@app.post("/render")
def render(req: RenderReq):
    html = TPL.render(
        algo_name=req.algo_name,
        big_o=req.big_o,
        recurrence=req.recurrence,
        explanations=req.explanations,
    )
    md_lines = [f"## {req.big_o}"]
    if req.algo_name: md_lines.append(f"### {req.algo_name}")
    if req.recurrence: md_lines.append(f"**Recurrence:** {req.recurrence}")
    if req.explanations:
        md_lines.append("")
        md_lines += [f"- {e}" for e in req.explanations]
    return {"html": html, "markdown": "\n".join(md_lines)}
