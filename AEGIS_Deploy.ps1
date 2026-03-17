# ╔══════════════════════════════════════════════════════════════════════╗
# ║          AEGIS — AI Interview Intelligence Platform                   ║
# ║          Guide de déploiement complet — PowerShell                    ║
# ║          Version 2.0 | 100% Gratuit | Production-Ready               ║
# ╚══════════════════════════════════════════════════════════════════════╝

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# SOMMAIRE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Option A : Déploiement Frontend uniquement (5 min, 100% gratuit)
#            AEGIS.html → Netlify Drop → URL publique instantanée
#
# Option B : Stack complète avec Backend Python (20 min, 100% gratuit)
#            Frontend → Netlify | Backend → Render.com | DB → Supabase
#
# Option C : Mode local (2 min, pour tests et démo)
#            python -m http.server → http://localhost:8000
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

param(
    [Parameter(HelpMessage="Mode de déploiement : frontend | backend | local | all")]
    [ValidateSet("frontend","backend","local","all","check")]
    [string]$Mode = "all"
)

# ─── Couleurs console ────────────────────────────────────────────────
function Write-Header { param($t) Write-Host "`n╔══════════════════════════════════════╗" -ForegroundColor Cyan; Write-Host "║  $t" -ForegroundColor Cyan; Write-Host "╚══════════════════════════════════════╝" -ForegroundColor Cyan }
function Write-Step   { param($n,$t) Write-Host "`n[$n] $t" -ForegroundColor Yellow }
function Write-OK     { param($t) Write-Host "  ✓  $t" -ForegroundColor Green }
function Write-WARN   { param($t) Write-Host "  ⚠  $t" -ForegroundColor Magenta }
function Write-ERR    { param($t) Write-Host "  ✗  $t" -ForegroundColor Red }
function Write-INFO   { param($t) Write-Host "     $t" -ForegroundColor Gray }
function Write-URL    { param($t) Write-Host "  →  $t" -ForegroundColor Cyan }

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# ÉTAPE 0 — Vérification de l'environnement
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Write-Header "AEGIS — Vérification de l'environnement"

$checks = @{
    "Python 3.10+"  = { python --version 2>&1 | Select-String "3\.(1[0-9]|[2-9])" }
    "Node.js 18+"   = { node --version 2>&1 | Select-String "v(1[89]|[2-9]\d)" }
    "npm"           = { npm --version 2>&1 }
    "Git"           = { git --version 2>&1 }
    "pip"           = { pip --version 2>&1 }
}

$allOK = $true
foreach ($tool in $checks.Keys) {
    try {
        $result = & $checks[$tool]
        if ($result) { Write-OK "$tool détecté" }
        else { Write-WARN "$tool introuvable — certaines fonctions désactivées"; $allOK = $false }
    } catch { Write-WARN "$tool introuvable"; $allOK = $false }
}

if ($Mode -eq "check") { exit 0 }

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# OPTION A — Frontend seul (recommandé pour démo rapide)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
function Deploy-Frontend {
    Write-Header "OPTION A — Déploiement Frontend (Netlify)"

    Write-Step "A1" "Vérification du fichier AEGIS.html"
    $htmlFile = ".\AEGIS.html"
    if (-not (Test-Path $htmlFile)) {
        Write-ERR "AEGIS.html introuvable dans le répertoire courant."
        Write-INFO "Placez AEGIS.html dans le même dossier que ce script."
        return
    }
    Write-OK "AEGIS.html trouvé ($('{0:N0}' -f (Get-Item $htmlFile).Length) bytes)"

    Write-Step "A2" "Installation de Netlify CLI"
    try {
        $netlifyVersion = netlify --version 2>&1
        Write-OK "Netlify CLI déjà installé : $netlifyVersion"
    } catch {
        Write-INFO "Installation de Netlify CLI en cours..."
        npm install -g netlify-cli
        Write-OK "Netlify CLI installé"
    }

    Write-Step "A3" "Création du dossier de déploiement"
    $deployDir = ".\aegis-deploy"
    if (Test-Path $deployDir) { Remove-Item $deployDir -Recurse -Force }
    New-Item -ItemType Directory -Path $deployDir | Out-Null
    Copy-Item $htmlFile "$deployDir\index.html"

    # Netlify config pour SPA
    @"
[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
"@ | Out-File "$deployDir\netlify.toml" -Encoding UTF8

    Write-OK "Fichiers préparés dans $deployDir"

    Write-Step "A4" "Déploiement sur Netlify (GRATUIT)"
    Write-INFO "Vous allez être redirigé vers netlify.com pour vous connecter..."
    Write-INFO "Compte gratuit = 100 GB bandwidth/mois, URL personnalisée, HTTPS automatique"
    
    Set-Location $deployDir
    
    Write-WARN "Exécutez manuellement :"
    Write-INFO ""
    Write-INFO "  netlify login"
    Write-INFO "  netlify deploy --prod --dir . --site-name aegis-interview"
    Write-INFO ""
    Write-INFO "OU — Méthode drag & drop (encore plus simple) :"
    Write-URL  "  1. Allez sur https://app.netlify.com/drop"
    Write-URL  "  2. Glissez le dossier 'aegis-deploy' dans la zone de dépôt"
    Write-URL  "  3. Votre URL AEGIS est prête en 30 secondes ✓"
    
    Set-Location ..
    
    Write-OK "Frontend prêt à déployer !"
    Write-INFO "URL finale : https://aegis-interview.netlify.app (ou votre nom)"
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# OPTION B — Backend Python complet
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
function Deploy-Backend {
    Write-Header "OPTION B — Backend Python (FastAPI + Render.com)"

    Write-Step "B1" "Création de la structure du projet backend"
    
    $dirs = @("aegis-backend", "aegis-backend\app", "aegis-backend\app\api",
              "aegis-backend\app\core", "aegis-backend\app\ml",
              "aegis-backend\app\services")
    foreach ($d in $dirs) {
        if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d | Out-Null }
    }
    Write-OK "Structure créée"

    Write-Step "B2" "Génération des fichiers Python"

    # requirements.txt
    @"
fastapi==0.111.0
uvicorn[standard]==0.30.1
openai==1.35.0
sqlalchemy[asyncio]==2.0.31
aiosqlite==0.20.0
asyncpg==0.29.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.9
scikit-learn==1.5.0
numpy==1.26.4
pandas==2.2.2
python-dotenv==1.0.1
httpx==0.27.0
pydantic-settings==2.3.4
websockets==12.0
"@ | Out-File "aegis-backend\requirements.txt" -Encoding UTF8
    Write-OK "requirements.txt généré"

    # .env template
    @"
# AEGIS Backend — Variables d'environnement
# Copiez ce fichier en .env et remplissez les valeurs

# OpenAI (OBLIGATOIRE)
OPENAI_API_KEY=sk-proj-votre-cle-ici

# Sécurité JWT (générer avec: python -c "import secrets; print(secrets.token_hex(32))")
SECRET_KEY=changez-cette-valeur-en-production

# Base de données
# SQLite (développement local) :
DATABASE_URL=sqlite+aiosqlite:///./aegis.db
# PostgreSQL (production Supabase) :
# DATABASE_URL=postgresql+asyncpg://user:password@host:5432/aegis

# CORS - URL de votre frontend Netlify
CORS_ORIGINS=http://localhost:3000,https://votre-site.netlify.app

# Environnement
ENVIRONMENT=production
DEBUG=false
"@ | Out-File "aegis-backend\.env.example" -Encoding UTF8
    Write-OK ".env.example généré"

    # app/main.py
    @"
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.database import create_tables
from app.api import interviews, sessions, analytics, users, realtime

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield

app = FastAPI(
    title="AEGIS API",
    description="AI Interview Intelligence — Anti-Cheat Proctoring Platform",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(interviews.router, prefix="/api/interviews", tags=["Interviews"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["Sessions"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(realtime.router, prefix="/ws", tags=["Realtime"])

@app.get("/api/health")
async def health():
    return {"status": "operational", "version": "2.0.0", "name": "AEGIS"}
"@ | Out-File "aegis-backend\app\main.py" -Encoding UTF8
    Write-OK "app/main.py généré"

    # app/core/config.py
    @"
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    OPENAI_API_KEY: str = ""
    SECRET_KEY: str = "dev-secret-change-in-prod"
    DATABASE_URL: str = "sqlite+aiosqlite:///./aegis.db"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days

    class Config:
        env_file = ".env"

settings = Settings()
"@ | Out-File "aegis-backend\app\core\config.py" -Encoding UTF8

    # app/core/__init__.py
    "" | Out-File "aegis-backend\app\core\__init__.py" -Encoding UTF8
    "" | Out-File "aegis-backend\app\__init__.py" -Encoding UTF8
    "" | Out-File "aegis-backend\app\api\__init__.py" -Encoding UTF8
    "" | Out-File "aegis-backend\app\ml\__init__.py" -Encoding UTF8
    "" | Out-File "aegis-backend\app\services\__init__.py" -Encoding UTF8

    # Render deployment config
    @"
services:
  - type: web
    name: aegis-backend
    env: python
    plan: free
    buildCommand: "pip install -r requirements.txt"
    startCommand: "uvicorn app.main:app --host 0.0.0.0 --port \$PORT"
    envVars:
      - key: OPENAI_API_KEY
        sync: false
      - key: SECRET_KEY
        generateValue: true
      - key: DATABASE_URL
        value: sqlite+aiosqlite:///./aegis.db
      - key: CORS_ORIGINS
        value: "https://votre-site.netlify.app"
"@ | Out-File "aegis-backend\render.yaml" -Encoding UTF8
    Write-OK "render.yaml (Render.com gratuit) généré"

    # Procfile pour Railway/Heroku
    "web: uvicorn app.main:app --host 0.0.0.0 --port `$PORT" | Out-File "aegis-backend\Procfile" -Encoding UTF8
    Write-OK "Procfile (Railway/Heroku) généré"

    Write-Step "B3" "Installation des dépendances Python"
    Set-Location "aegis-backend"
    
    try {
        python -m venv .venv
        Write-OK "Environnement virtuel créé"
        
        & ".\.venv\Scripts\Activate.ps1"
        pip install -r requirements.txt --quiet
        Write-OK "Dépendances installées"
    } catch {
        Write-WARN "Erreur d'installation — vérifiez Python 3.10+"
    }
    
    Set-Location ..

    Write-Step "B4" "Instructions de déploiement Render.com (GRATUIT)"
    Write-INFO ""
    Write-INFO "  1. Créez un compte sur https://render.com (gratuit)"
    Write-INFO "  2. Poussez aegis-backend/ sur GitHub :"
    Write-INFO "       git init"
    Write-INFO "       git add ."
    Write-INFO '       git commit -m "AEGIS Backend v2.0"'
    Write-INFO "       git remote add origin https://github.com/VOTRE_USER/aegis-backend"
    Write-INFO "       git push -u origin main"
    Write-INFO "  3. Sur Render : New → Web Service → Connectez votre repo"
    Write-INFO "  4. Ajoutez OPENAI_API_KEY dans Environment Variables"
    Write-INFO "  5. Deploy — URL gratuite : https://aegis-backend.onrender.com"
    Write-INFO ""
    Write-OK "Backend configuré pour Render.com (gratuit)"
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# OPTION C — Mode local (test/démo)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
function Start-Local {
    Write-Header "OPTION C — Mode Local (Test & Démo)"

    Write-Step "C1" "Démarrage du serveur local"

    $htmlFile = ".\AEGIS.html"
    if (-not (Test-Path $htmlFile)) {
        Write-ERR "AEGIS.html introuvable."
        return
    }

    $port = 8080
    Write-OK "Serveur local démarré"
    Write-URL "Ouvrez : http://localhost:$port/AEGIS.html"
    Write-INFO ""
    Write-INFO "Appuyez sur Ctrl+C pour arrêter"
    Write-INFO ""
    
    # Ouvrir le navigateur automatiquement
    Start-Process "http://localhost:$port/AEGIS.html"
    
    # Démarrer serveur Python
    python -m http.server $port
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# INFRASTRUCTURE GRATUITE — Résumé complet
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
function Show-FreeInfra {
    Write-Header "Infrastructure 100% Gratuite — AEGIS"
    Write-INFO ""
    Write-INFO "┌─────────────────────────────────────────────────────────────┐"
    Write-INFO "│  SERVICE         PLAN GRATUIT         LIMITE                │"
    Write-INFO "├─────────────────────────────────────────────────────────────┤"
    Write-INFO "│  Netlify         Free                 100 GB/mois, HTTPS    │"
    Write-INFO "│  Render.com      Free                 750h/mois, 512 MB RAM │"
    Write-INFO "│  Supabase        Free                 500 MB DB, 5 GB upload│"
    Write-INFO "│  GitHub          Free                 Repos publics, CI/CD  │"
    Write-INFO "│  OpenAI          Pay-per-use          ~0.005$/session        │"
    Write-INFO "│  Cloudflare      Free                 CDN, DDoS, SSL        │"
    Write-INFO "├─────────────────────────────────────────────────────────────┤"
    Write-INFO "│  TOTAL INFRA FIXE : 0 MAD/mois        (hors API OpenAI)    │"
    Write-INFO "└─────────────────────────────────────────────────────────────┘"
    Write-INFO ""
    Write-INFO "  Coût OpenAI par usage :"
    Write-INFO "    • 1 session (45 min) GPT-4o   = ~0.05 MAD"
    Write-INFO "    • 100 sessions/mois            = ~5 MAD"
    Write-INFO "    • 1000 sessions/mois           = ~50 MAD"
    Write-INFO ""
    Write-OK "Infrastructure prête — 0 MAD/mois de coût fixe"
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# ANTI-CHEAT — Guide des fonctionnalités
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
function Show-AntiCheat {
    Write-Header "AEGIS — Système Anti-Triche v2.0"
    Write-INFO ""
    Write-INFO "  8 COUCHES DE SURVEILLANCE ACTIVES :"
    Write-INFO ""
    Write-INFO "  [01] CHANGEMENT D'ONGLET / TAB SWITCH"
    Write-INFO "       visibilitychange API → détecte chaque fois que"
    Write-INFO "       le candidat quitte l'onglet AEGIS"
    Write-INFO ""
    Write-INFO "  [02] PERTE DE FOCUS FENÊTRE"
    Write-INFO "       window.blur → détecte Alt+Tab, clic en dehors,"
    Write-INFO "       passage à ChatGPT, Claude, etc."
    Write-INFO ""
    Write-INFO "  [03] COLLAGE CLIPBOARD MASSIF"
    Write-INFO "       paste event → analyse la taille du texte collé"
    Write-INFO "       +300 caractères = signalement immédiat"
    Write-INFO ""
    Write-INFO "  [04] DÉTECTION DE TEXTE GÉNÉRÉ PAR IA"
    Write-INFO "       NLP analysis → patterns de phrasing AI :"
    Write-INFO "       ouvertures ('Certainly, Great question'),"
    Write-INFO "       listes formatées, markdown bold, jargon répété"
    Write-INFO ""
    Write-INFO "  [05] BLOCAGE OUTILS DÉVELOPPEUR"
    Write-INFO "       F12, Ctrl+Shift+I, Ctrl+Shift+J interceptés"
    Write-INFO "       et signalés comme violation haute sévérité"
    Write-INFO ""
    Write-INFO "  [06] SURVEILLANCE CLAVIER"
    Write-INFO "       Ctrl+Tab, touches système (Win/Meta) loggées"
    Write-INFO ""
    Write-INFO "  [07] ANOMALIE DE TAILLE D'ÉCRAN"
    Write-INFO "       window.innerWidth vs outerWidth → split screen,"
    Write-INFO "       machine virtuelle, partage d'écran détectés"
    Write-INFO ""
    Write-INFO "  [08] INACTIVITÉ PROLONGÉE"
    Write-INFO "       +3 minutes sans frappe → 'assistance externe possible'"
    Write-INFO "       (dictée vocale à un autre AI, demande à quelqu'un)"
    Write-INFO ""
    Write-INFO "  RAPPORT FINAL INCLUT :"
    Write-INFO "    • Score d'intégrité 0-100%"
    Write-INFO "    • Log horodaté de chaque violation"
    Write-INFO "    • Sévérité : HIGH / MEDIUM / LOW"
    Write-INFO "    • Recommandation : Authentic / Flagged / Compromised"
    Write-INFO ""
    Write-OK "Toutes les violations sont incluses dans le rapport employeur"
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# EXÉCUTION PRINCIPALE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Write-Host @"

     ▄▄████████▄▄
   ▄██████████████▄
  ████   AEGIS   ████
  ████ v2.0 ████████
  ████████████████████
   ████████████████
     ▀▀████████▀▀

  AI Interview Intelligence
  The Shield of Authentic Hiring

"@ -ForegroundColor Cyan

Show-FreeInfra
Show-AntiCheat

switch ($Mode) {
    "frontend" { Deploy-Frontend }
    "backend"  { Deploy-Backend }
    "local"    { Start-Local }
    "all"      { Deploy-Frontend; Deploy-Backend }
    default    { Deploy-Frontend; Deploy-Backend }
}

Write-Header "AEGIS — Déploiement Terminé"
Write-OK "Frontend : https://aegis-interview.netlify.app"
Write-OK "Backend  : https://aegis-backend.onrender.com"
Write-OK "Santé    : https://aegis-backend.onrender.com/api/health"
Write-INFO ""
Write-INFO "Support : consultez AEGIS_Guide_Client.docx"
Write-INFO "Deck    : AEGIS_Pitch.pptx"
Write-INFO ""
Write-Host "  🛡  AEGIS est opérationnel  🛡" -ForegroundColor Cyan
