# SkillGap AI

Production-ready AI web application for **resume and job-readiness analysis**: upload a resume PDF, set a target role (and optional job description), and get a market-aware readiness score, skill match/gap analysis, and a 30-day improvement roadmap.

## Features

- **Resume PDF upload** – Extract text with pdfplumber
- **Target job role** – With optional full job description for better matching
- **Skill extraction** – spaCy + regex for resume and JD
- **Semantic similarity** – Hugging Face `all-MiniLM-L6-v2` embeddings + cosine similarity
- **Deterministic scoring** – Weighted formula (no LLM) for 0–100 readiness score
- **Gap analysis & roadmap** – Structured gaps and 30-day actionable roadmap
- **Dashboard** – Next.js + Tailwind + Chart.js analytics
- **Caching** – Redis for job embeddings to avoid recompute
- **Async** – FastAPI async endpoints; CPU-bound ML in thread pool

---

## Tech stack

| Layer      | Tech |
|-----------|------|
| Frontend  | Next.js (TypeScript), Tailwind CSS, Chart.js |
| Backend   | FastAPI (Python 3.11+), Pydantic, async |
| ML        | sentence-transformers (all-MiniLM-L6-v2), spaCy, scikit-learn |
| Database  | PostgreSQL, SQLAlchemy ORM |
| Cache     | Redis |

---

## Why this model?

- **Task**: Semantic similarity between skill phrases (resume vs job).
- **Choice**: `sentence-transformers/all-MiniLM-L6-v2`
  - Built for **sentence embeddings** and similarity (not raw BERT).
  - **Size/speed**: ~80MB, 384 dims, CPU-friendly; no GPU required.
  - **Quality**: Good balance for phrase-level matching.
- **Avoid**: Large LLMs for embedding (cost/latency); chatbot-only flows.

---

## How similarity is calculated

1. **Embeddings**: Each skill phrase (resume and job) is encoded with the sentence-transformers model → 384-d normalized vectors.
2. **Cosine similarity**: For each resume skill we compute similarity to every job skill: `cos(a,b) = dot(a,b)` (vectors already normalized). We use `sklearn.metrics.pairwise.cosine_similarity` for batched computation.
3. **Matching**: Each resume skill is assigned the **best-matching** job skill and that similarity score. Above a threshold (e.g. 0.45) → "matched"; job skills with no resume match → "gaps".

---

## How the scoring formula works

- **Match rate** = (number of job skills that have at least one resume match) / job_skills_count.
- **Bonus**: Resume-only skills (no job match) contribute a small bonus (capped).
- **Raw score** = `match_rate * 85 + min(bonus_count * 0.3, 15)` → then clamped to **0–100**.
- Fully deterministic; no LLM. Normalization is linear (no MinMax over user base) so scores are comparable across runs.

---

## How the system can scale

- **Embedding model**: Loaded **once** at startup (global singleton); no reload per request.
- **Job embeddings**: Cached in **Redis** by hash of job text; repeated JDs reuse embeddings.
- **CPU-bound ML**: Run in a **thread pool** from async FastAPI so the event loop is not blocked.
- **Horizontal scaling**: Stateless API; scale workers behind a load balancer; shared Redis (and optional PostgreSQL for history).
- **Deployment**: Dockerfile + docker-compose; deploy backend on **AWS** (ECS/Fargate, EKS) or **Render**; frontend on Vercel or same host with reverse proxy.

---

## Run instructions

### Backend (local)

**PowerShell (Windows)** — use `;` to chain commands:

```powershell
cd backend; pip install -r requirements.txt; python -m spacy download en_core_web_sm; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Bash (Linux/Mac)** or **PowerShell 7+**:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API: http://localhost:8000  
- Docs: http://localhost:8000/docs  

### Frontend (local)

```bash
cd frontend
npm install
npm run dev
```

- App: http://localhost:3000  
- Rewrites in `next.config.js` send `/api/v1/*` to the backend (port 8000).

### Docker

```bash
docker-compose up -d
# Backend: http://localhost:8000
# Run frontend separately or build a separate frontend image and proxy.
```

### Environment (optional)

Create `backend/.env`:

```env
REDIS_URL=redis://localhost:6379/0
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/skillgap
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
MAX_UPLOAD_SIZE_MB=10
```

---

## Project structure (backend)

```
app/
  models/       # SQLAlchemy + Pydantic schemas
  services/     # analysis_service, cache_service
  ml/           # resume_parser, skill_extractor, embedding_engine,
                # similarity_engine, scoring_engine, roadmap_generator
  api/          # routes
  utils/        # exceptions
  config.py
  main.py
```

---

## API

- **POST** `/api/v1/analysis/analyze`  
  - Form: `file` (PDF), `target_role` (string), `job_description` (optional string).  
  - Response: JSON with `readiness_score`, `skill_matches`, `gaps`, `roadmap`, counts, `metadata`.

---

## Deploy (AWS / Render)

- **Backend**: Build from `backend/Dockerfile`; set `REDIS_URL` and `DATABASE_URL`; run with Gunicorn + Uvicorn workers if needed.
- **Frontend**: Build Next.js; set `NEXT_PUBLIC_API_URL` to backend URL if not using same-host proxy.
- **Redis**: ElastiCache (AWS) or Render Redis.
- **PostgreSQL**: RDS (AWS) or Render Postgres; run migrations (SQLAlchemy `Base.metadata.create_all` or Alembic) when you enable persistence.

---

## License

MIT.
