# ⚡ AEGIS — Authentic Interview Intelligence Platform

> *Where talent proves itself — live.*

AEGIS est une plateforme SaaS d'entretien augmenté par IA. Elle combine **GPT-4o streaming**, un **système anti-triche multicouche**, et un **pipeline ML de scoring calibré**.

---

## 🏗 Architecture

```
aegis/
├── backend/                    # FastAPI Python Backend
│   ├── main.py                 # Application entry point
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── render.yaml             # Déploiement Render.com (gratuit)
│   ├── .env.example            # Template de configuration
│   └── app/
│       ├── api/                # Routers FastAPI
│       │   ├── auth.py         # Register / Login / JWT
│       │   ├── sessions.py     # CRUD sessions d'entretien
│       │   ├── streaming.py    # SSE + WebSocket live
│       │   ├── analytics.py    # Dashboard analytique
│       │   └── questions.py    # Banque de questions + seed
│       ├── core/
│       │   ├── config.py       # Pydantic Settings (.env)
│       │   ├── database.py     # SQLAlchemy async + sessions
│       │   └── security.py     # JWT + bcrypt
│       ├── models/             # SQLAlchemy ORM
│       │   ├── user.py
│       │   ├── session.py      # InterviewSession + Message
│       │   ├── question.py
│       │   └── evaluation.py
│       ├── schemas/            # Pydantic validation
│       │   ├── user.py
│       │   └── session.py
│       ├── services/
│       │   └── ai_service.py   # GPT-4o streaming + scoring
│       └── ml/
│           └── scoring_pipeline.py  # Calibration ML anti-biais
│
├── frontend/
│   ├── index.html              # SPA complète (React 18, zero build)
│   ├── netlify.toml            # Déploiement Netlify (gratuit)
│   └── src/
│       └── services/
│           └── api.js          # Client API + SSE streaming
│
├── docker-compose.yml          # Dev local complet
├── .gitignore
└── README.md
```

---

## 🚀 Démarrage Rapide

### Option 1 — Script PowerShell (Windows)
```powershell
.\AEGIS_Deploy_PowerShell.ps1
```

### Option 2 — Manuel (tous OS)

```bash
# 1. Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Éditez .env et ajoutez OPENAI_API_KEY

uvicorn main:app --reload --port 8000

# 2. Frontend (autre terminal)
cd frontend
python -m http.server 3000
# Ouvrez http://localhost:3000
```

### Option 3 — Docker Compose
```bash
cp backend/.env.example backend/.env
# Ajoutez OPENAI_API_KEY dans backend/.env
docker-compose up --build
# Frontend: http://localhost:3000
# API docs: http://localhost:8000/docs
```

---

## 🌐 Déploiement Production (0 €/mois)

| Composant | Service | Plan gratuit |
|-----------|---------|--------------|
| Frontend  | [Netlify](https://netlify.com) | 100GB/mois, SSL auto |
| Backend   | [Render.com](https://render.com) | 750h compute |
| Database  | [Supabase](https://supabase.com) | 500MB PostgreSQL |
| CI/CD     | GitHub Actions | Illimité |

### Deploy Frontend (Netlify)
1. Allez sur [app.netlify.com](https://app.netlify.com)
2. Drag & Drop le dossier `frontend/`
3. URL disponible en 30 secondes

### Deploy Backend (Render)
1. Poussez le code sur GitHub
2. Render.com → New Web Service → connectez le repo
3. Root directory: `backend`
4. Build: `pip install -r requirements.txt`
5. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Ajoutez `OPENAI_API_KEY` dans Environment Variables

---

## 🛡 Système Anti-Triche

AEGIS surveille 8 vecteurs simultanément :

| Détection | Sévérité |
|-----------|----------|
| Changement onglet/fenêtre | CRITIQUE |
| Perte de focus navigateur | ÉLEVÉ |
| Copier-coller massif (>200 car) | CRITIQUE |
| Patterns texte IA détectés | CRITIQUE |
| Raccourcis DevTools (F12) | ÉLEVÉ |
| Redimensionnement suspect | MODÉRÉ |
| Inactivité prolongée (3min+) | MODÉRÉ |
| Fréquence copier-coller | FAIBLE |

Un **score d'intégrité** (0–100%) est calculé en temps réel et inclus dans le rapport final.

---

## 🧠 Stack Technologique

- **IA** : OpenAI GPT-4o (streaming SSE + Function Calling)
- **Backend** : FastAPI + SQLAlchemy async + WebSockets
- **Auth** : JWT + bcrypt
- **ML** : scikit-learn calibration pipeline (correction biais GPT)
- **Frontend** : React 18 (SPA zero-build) + design system custom
- **DB** : SQLite (dev) / PostgreSQL (prod via Supabase)
- **Déploiement** : Netlify + Render + Supabase (0€/mois)

---

## 📊 ML Scoring Pipeline

Le pipeline corrige les biais connus de GPT-4o :

```python
adjustments = {
    "length_penalty":     -1.5,  # GPT sur-note les réponses longues
    "concreteness_bonus": +4.0,  # Métriques et exemples récompensés
    "filler_penalty":     -1.2,  # Tics de langage pénalisés
    "engagement_bonus":   +1.5,  # Questions clarificatrices valorisées
    "integrity_penalty":  -3.0,  # Violations anti-triche déduites
}
# Z-score normalization: μ_gpt=72 → μ_calib=65, σ=15
```

---

## 📡 API Reference

```bash
# Health
GET  /api/health

# Auth
POST /api/v1/auth/register
POST /api/v1/auth/login

# Sessions
POST /api/v1/sessions/
GET  /api/v1/sessions/
GET  /api/v1/sessions/{id}
POST /api/v1/sessions/{id}/end

# Streaming
POST /api/v1/stream/chat        # SSE streaming
POST /api/v1/stream/score       # ML-calibrated scoring
POST /api/v1/stream/hint        # Contextual hints
POST /api/v1/stream/detect-ai   # AI text detection
WS   /api/v1/stream/ws/{id}     # WebSocket live session

# Data
GET  /api/v1/analytics/dashboard
GET  /api/v1/questions/

# Docs
GET  /docs   (dev only)
```

---

## 🧪 Tests

```bash
cd backend
pip install pytest pytest-asyncio
pytest tests/ -v
```

---

## 📄 Licence

Propriétaire — AEGIS Platform © 2025. Tous droits réservés.
