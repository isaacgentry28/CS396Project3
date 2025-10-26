\# CS396 Project 3 — Algorithm Complexity Analyzer (Microservices + Docker)



Four-container microservice system that analyzes algorithm time complexity:



\- \*\*gateway\*\* (8080) — orchestrates analysis

\- \*\*big\_o\*\* (8090) — infers Big-O from code snippet heuristics

\- \*\*recurrence\*\* (8091) — solves recurrences `T(n)=a\*T(n/b)+f(n)` via Master Theorem

\- \*\*presenter\*\* (8092) — formats result as HTML + Markdown



\## Run locally



\*\*Prereqs:\*\* Docker Desktop (Win/macOS) or Docker Engine + Compose (Linux)



```bash

docker compose up --build



