# SkillPath AI — Personalized Career Guidance & Intelligent Job Matching System

> **Built for:** NxtWave MCP Mega Workshop • Project 5 (Upgraded)  
> **Tech Stack:** Python • Flask • Streamlit • SQLite • Sentence Transformers • FAISS • Pydantic • MCP • Pytest

SkillPath AI is an end-to-end AI-powered career guidance platform that generates personalized learning roadmaps, performs intelligent semantic job discovery, and calculates transparent hybrid match scores to help college students land tech internships.

---

## ✨ What's Inside

| Feature | Implementation |
|---|---|
| **Career Roadmap Generator** | Deterministic gap analysis + feasibility scheduling (H / [D × 7]) |
| **Diagnostic Skill Assessment** | 6-question per-category quiz with score-weighted gap blending |
| **Semantic Job Search** | FAISS + `all-MiniLM-L6-v2` SentenceTransformers (TF-IDF fallback) |
| **Hybrid Job Ranking** | 4-part formula: Skill (40%) + Semantic (35%) + Experience (15%) + Preference (10%) |
| **Grounded AI Explanations** | Pydantic `JobMatchExplanation` schema + Gemini API (rule-based fallback) |
| **Candidate Profile** | SQLite persistence for skills, target roles, locations |
| **Job Bookmarking** | Save/unsave listings with SQLite `saved_jobs` table |
| **MCP Server** | 10 JSON-RPC 2.0 tools for Cursor AI / Claude Desktop integration |
| **Evaluation Benchmark** | Precision@5, Recall@5, MRR across 10 annotated queries |
| **Test Suite** | 24 Pytest tests covering DB, ranking math, semantic search, Pydantic, MCP |

---

## 🏗️ Architecture

```
app.py               ← Flask web server (all routes + API endpoints)
streamlit_app.py     ← Streamlit interactive dashboard (7 tabs)
database.py          ← Core SQLite schema (students, roadmaps, assessments)
job_database.py      ← Job tables: jobs, candidate_profiles, saved_jobs
sample_jobs_data.py  ← 130 realistic sample listings across 10 categories
semantic_search.py   ← FAISS + SentenceTransformer search + TF-IDF fallback
job_matcher.py       ← Hybrid 4-part ranking formula (fully deterministic)
job_explainer.py     ← Pydantic JobMatchExplanation + Gemini/rule-based engine
mcp_server.py        ← JSON-RPC 2.0 MCP server with 10 tools
evaluation.py        ← IR evaluation benchmark (Precision@5, Recall@5, MRR)
recommendation_engine.py  ← Skill-gap analysis and workload feasibility
ai_mentor.py         ← AI mentor (Gemini/Groq/OpenAI + offline fallback)
assessment_data.py   ← 6 career paths with quiz questions and benchmarks
tests/
  test_skillpath.py      ← 11 existing roadmap/mentor tests
  test_job_matching.py   ← 13 new tests (DB, ranking, FAISS, Pydantic, MCP)
```

---

## 🔢 Hybrid Ranking Formula

```
Final Score = (Skill Match × 0.40) + (Semantic Similarity × 0.35)
            + (Experience Fit × 0.15) + (Preference Match × 0.10)
```

All component scores are **deterministically calculated in Python** — no LLM decides the percentage. The score is fully explainable and reproducible.

---

## 🤖 Semantic Search (FAISS + SentenceTransformers)

The search engine converts every job description into a 384-dimensional vector using `all-MiniLM-L6-v2` and stores them in a FAISS `IndexFlatIP` (cosine similarity via inner product). Queries are embedded at search time for real semantic retrieval — not keyword matching.

**Evaluation Results (10-query benchmark):**
- **Mean Precision@5: 92.0%**  
- **Mean Recall@5: 25.2%** (of relevant-category jobs)
- **Mean MRR: 1.000** (top result always relevant)

---

## 🛠️ MCP Server Tools (10 total)

Connect to Cursor AI or Claude Desktop by pointing the MCP config to `python mcp_server.py`.

| Tool | Description |
|---|---|
| `get_available_careers` | List all supported career pathways |
| `get_diagnostic_assessment` | Retrieve quiz questions for a career path |
| `generate_learning_roadmap` | Generate full roadmap with feasibility analysis |
| `analyze_skill_gaps` | Compare candidate skills vs industry benchmarks |
| `ask_career_mentor` | AI mentor response (Gemini/offline) |
| `search_jobs` | FAISS semantic job search with filters |
| `get_job_details` | Full job info by ID |
| `calculate_job_match` | Deterministic hybrid match score for a job |
| `get_recommended_jobs` | Ranked top jobs for candidate profile |
| `get_candidate_profile` | Load saved profile from SQLite |

---

## 🚀 Setup & Running

### Prerequisites
- Python 3.11+
- pip

### 1. Clone and install
```bash
git clone https://github.com/sarani-nowbottu/SkillPath-AI.git
cd SkillPath-AI
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment (optional — works offline by default)
```bash
cp .env.example .env
# Set AI_PROVIDER=gemini and AI_API_KEY=your_key for live AI explanations
```

### 3. Run Flask Web App
```bash
python app.py
# Open http://localhost:5000
```

### 4. Run Streamlit Dashboard
```bash
streamlit run streamlit_app.py
# Open http://localhost:8501
```

### 5. Run Tests
```bash
python -m pytest tests/ -v
# 24/24 passed ✓
```

### 6. MCP Server (Cursor AI / Claude Desktop)
```bash
python mcp_server.py
# or: python mcp_server.py --test  (runs built-in tool tests)
```

### Docker
```bash
docker build -t skillpath-ai .
docker run -p 5000:5000 -e AI_PROVIDER=none skillpath-ai
```

---

## 📂 Job Database

130 sample listings across 10 categories:
- Python Developer Intern
- AI/ML Intern
- Backend Developer Intern
- Data Analyst Intern
- Data Science Intern
- Generative AI Intern
- Software Engineer Intern
- Full Stack Developer Intern
- Cloud/DevOps Intern
- Machine Learning Intern

> ⚠️ All listings are **sample demo data** for development purposes. No real job openings or actual company hiring claims are represented.

---

## 🧪 Test Coverage

```
tests/test_skillpath.py    — 11 tests: skill-gap math, feasibility, DB, mentor, Flask routes
tests/test_job_matching.py — 13 tests: job DB, ranking formula, FAISS, TF-IDF, Pydantic, MCP, evaluation
```

---

*Built by Sarani Phanisree Nowbottu • SkillPath AI — NxtWave MCP Mega Workshop Project 5*
