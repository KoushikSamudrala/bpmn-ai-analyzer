# 🤖 BPMN-basierter Geschäftsprozess-Analyzer mit KI & Power-BI-Anbindung

> AI-powered ITSM-compliant Business Process Analyzer: NLP extraction → BPMN 2.0 XML → KPI Dashboard in Power BI, automated via n8n.

![Python](https://img.shields.io/badge/Python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green) ![BPMN](https://img.shields.io/badge/BPMN-2.0-orange) ![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## 📐 Architecture

```
[Raw Process Text Input]
        ↓
[FastAPI /analyze endpoint]
        ↓
[NLP Engine: spaCy + Gemini API] ──→ [BPMN XML via pm4py]
        ↓                                     ↓
[PostgreSQL: KPI + process logs]    [BPMN Export /export/bpmn]
        ↓
[n8n Workflow Automation] ──→ [Scheduled triggers / Webhooks]
        ↓
[Power BI REST API] ──→ [KPI Dashboard: SLA, Bottlenecks, Cycle Time]
```

---

## 🧱 Modules

| Module | Folder | Description |
|--------|--------|-------------|
| Backend API | `backend/` | FastAPI app with NLP, BPMN, KPI endpoints |
| Automation | `n8n/` | n8n workflow JSON exports |
| BI Export | `powerbi/` | Script to push KPI data to Power BI |
| Tests | `tests/` | Unit tests for each module |

---

## 🚀 Quickstart

### 1. Clone the repo
```bash
git clone https://github.com/KoushikSamudrala/bpmn-ai-analyzer.git
cd bpmn-ai-analyzer
```

### 2. Set up environment
```bash
cp .env.example .env
# Fill in your GEMINI_API_KEY and DATABASE_URL
```

### 3. Run with Docker Compose
```bash
docker-compose up --build
```

### 4. Access the API
- Swagger UI: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

---

## 📦 Tech Stack

- **NLP**: spaCy, Google Gemini 1.5 Flash API
- **BPMN**: pm4py (Process Mining for Python)
- **Backend**: FastAPI, Pydantic, Uvicorn
- **Database**: PostgreSQL + SQLAlchemy
- **Automation**: n8n (self-hosted)
- **Dashboard**: Power BI REST API
- **Infra**: Docker, Docker Compose

---

## 🗂️ Project Structure

```
bpmn-ai-analyzer/
├── backend/
│   ├── main.py
│   ├── nlp_engine.py
│   ├── bpmn_generator.py
│   ├── kpi_service.py
│   ├── models.py
│   ├── database.py
│   └── requirements.txt
├── n8n/
│   └── workflows/
│       └── itsm_process_trigger.json
├── powerbi/
│   ├── kpi_export.py
│   └── README.md
├── tests/
│   ├── test_nlp.py
│   ├── test_api.py
│   └── test_bpmn.py
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 📄 License

MIT License — feel free to fork and adapt.

---

## 👤 Author

**Koushik Samudrala** — [GitHub](https://github.com/KoushikSamudrala) | [LinkedIn](https://linkedin.com/in/koushik-samudrala)
