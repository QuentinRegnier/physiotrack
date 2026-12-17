# PhysioTrack

**A self-hosted, scientific physiological monitoring, body-composition, and metabolic-health platform.**

> **French documentation:** [README.fr.md](./README.fr.md)

> **Medical Principle & Disclaimer:** PhysioTrack is an informational quantitative monitoring platform designed to complement — **never replace** — physicians, clinical examinations, laboratory interpretation, or medical care. It does not diagnose medical conditions, prescribe treatments, or provide diet/workout coaching. It organizes longitudinal observations, transparent scientific formulas, verified reference comparisons, and bilingual clinical summaries that you can discuss with healthcare professionals.

---

## 1. Architecture Overview

PhysioTrack uses a clean, privacy-first, self-hosted three-tier architecture with zero third-party tracking or external analytics:

- **Backend (`backend/`)**: Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic migrations, PostgreSQL 16 (`psycopg`), NumPy, SciPy, Pandas, ReportLab (bilingual PDF reports), PyJWT + bcrypt authentication, OpenAPI (`/api/v1/docs`).
- **Frontend (`frontend/`)**: React 19, TypeScript, Vite, Tailwind CSS v4, Recharts, TanStack Query, i18next (complete English & French localization), Progressive Web App (`vite-plugin-pwa` with manifest, icons, Workbox app-shell caching, and honest offline sync handling that blocks unconfirmed offline medical writes).
- **Database (`database/`)**: PostgreSQL 16 with persistent Docker volume (`physiotrack_pgdata`), immutable historical observations (never overwriting prior dates), soft-delete recoverability, GDPR right-to-erasure cascade deletion, and audit logging.

---

## 2. Implemented Capabilities

### 2.1 Longitudinal Data Model & Provenance
- **Personal Profile** with explicit separation between biological sex (used by scientific equations) and optional gender identity, plus immutable profile change history (`user_profile_history`).
- **Anthropometric Measurements**: weight, height, waist, hip, neck, chest, arm, thigh, calf, sagittal abdominal diameter, grip strength, and custom circumferences — every observation stored with timestamp, raw unit, source category (`PERSONAL`, `MEDICAL`, `DEVICE`, `IMPORTED`), method, device/lab, conditions, and notes.
- **Body Composition**: supports RENPHO MorphoScan Base (BIA), other BIA scales, DXA, MRI, CT, Air Displacement Plethysmography, skinfolds, and ultrasound; explicitly surfaces BIA hydration limitations and never treats BIA estimates as clinically equivalent to DXA/MRI.
- **Laboratory Results**: all 7 panels (hematology, glycemic/metabolic, lipid profile, renal, hepatic, inflammation, other), preserving submitted raw values/units verbatim, fasting status, and explicitly separating **standard CRP** from **hs-CRP**.
- **Clinical Information**: diagnoses (with discrete `no_diagnosis_known`, `diagnosed`, `under_investigation`, `unknown`, `not_provided` states — never assuming `No`), medications, and longitudinal timeline event annotations overlaid on progress charts.

### 2.2 Scientific Calculation Engine (`backend/app/scientific/`)
Every indicator exposes its formula, input observations, units, missing inputs, warnings, limitations, confidence level, and verified source citation:
- **Anthropometry**: BMI, WHtR, WHR, ABSI (Krakauer & Krakauer 2012), BRI (Thomas et al. 2013), BAI (Bergman et al. 2011), RFM (Woolcott & Bergman 2018), Conicity Index (Valdez 1991), AVI (Guerrero-Romero & Rodríguez-Morán 2003), WWI (Park et al. 2018).
- **Body Composition**: FMI, FFMI, SMI (height-indexed & %), ALMI (EWGSOP2 / Janssen).
- **Metabolic & Glycemic**: HOMA-IR, QUICKI, TyG Index, LAP (Kahn 2005), VAI (Amato et al. 2010), Non-HDL Cholesterol, TG/HDL, TC/HDL, LDL/HDL ratios.
- **Cardiovascular**: Pulse Pressure, Approximate MAP (explicitly labeled as an estimate), ESC SCORE2 (ages 40–69) and ESC SCORE2-OP (ages 70–89) with European risk-region applicability checks.

### 2.3 Verified Reference Registry (`backend/app/references/`)
18 verified primary publications and clinical guidelines (WHO, Ashwell/NICE, Krakauer, Thomas, Bergman, Woolcott, Valdez, Guerrero-Romero, Park, Schutz/GLIM, EWGSOP2, Janssen, ADA, Matthews, Katz, Simental-Mendía, Amato, Kahn, ESC/EAS, McLaughlin, PSC, ESC BP 2024, Meaney, ESC SCORE2/SCORE2-OP 2021, KDIGO 2024, AHA/CDC hs-CRP, Forbes 1987) with DOI/PMID links and explicit separation of screening, diagnostic, risk, treatment, and research thresholds.

### 2.4 Alert Engine (FSM), Combined Rules & Data Quality
- **Finite-State Machine (FSM)** alert lifecycle (`NORMAL`, `WATCH`, `ABNORMAL`, `CONCERNING`, `URGENT`, `RESOLVED`) with immutable transition logs (`alert_transitions`), confirmation counters, acknowledgment, and reasoned resolution. Alerts never silently vanish when newer measurements are absent.
- **Anti-double-counting combined cardiometabolic rules** (Metabolic Syndrome cluster, Atherogenic Dyslipidemia + Central Adiposity, Severe Dysglycemia + Central Adiposity, etc.) and urgent safety escalation rules (hypertensive crisis, severe hyperglycemia, acute kidney decline).
- **5-Dimension Data Quality Engine**: checks completeness, plausibility, freshness, method consistency (e.g. BIA vs DXA mixing), and cross-variable contradictions.

### 2.5 Personalized Multi-Objective Target Optimization (`backend/app/optimization/`)
- Builds the individual physiological state vector **X** and computes composition-aware target intervals (weight, fat mass, fat-free mass preservation, waist circumference) rather than generic BMI targets.
- Generates a **multi-objective Pareto frontier** trading off adiposity reduction against lean-mass preservation, accompanied by a **Forbes (1987)** companion lean-fat curve with explicit physiological caveats and uncertainty margins.

### 2.6 Longitudinal Analytics, Import, Export & Bilingual PDF
- Multi-period aggregation (`daily`, `weekly`, `monthly`, `quarterly`, `yearly`), raw vs rolling smoothing toggle, clinical event annotations, and date-to-date snapshot comparison.
- **Structured Import** (RENPHO MorphoScan CSV, standard CSV, PhysioTrack JSON) with **mandatory preview verification** before committing records.
- **Export**: full JSON backup, CSV archive, and **bilingual clinical PDF summaries** (`?lang=en` / `?lang=fr`).
- **GDPR Controls**: permanent cascading account erasure (`DELETE /api/v1/users/me`).

---

## 3. REST API Overview (`/api/v1/`)

Interactive OpenAPI documentation is available at `/api/v1/docs` (Swagger UI) and `/api/v1/openapi.json` when running locally or behind your reverse proxy.

| Domain | Endpoints |
|---|---|
| Auth & Settings | `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, `GET/PUT/DELETE /users/me`, `GET/PUT /users/me/settings` |
| Profile | `GET/PUT /profile`, `GET /profile/history` |
| Measurements | `POST/GET /measurements`, `GET /measurements/latest`, `GET /measurements/history`, `GET/PUT/DELETE /measurements/{id}` |
| Body Composition | `POST/GET /body-composition`, `GET /body-composition/latest`, `DELETE /body-composition/{id}` |
| Laboratory | `GET /labs/catalog`, `POST/GET /labs`, `GET /labs/latest`, `GET /labs/history`, `GET/PUT/DELETE /labs/{id}` |
| Clinical | `POST/GET/PUT/DELETE /clinical-records`, `POST/GET/DELETE /medications`, `POST/GET/DELETE /medical-events` |
| Indicators & Refs | `GET /indicators`, `POST /indicators/calculate`, `GET /indicators/results`, `GET /references` |
| Assessment & Alerts | `POST /assessment/run`, `GET /assessment/latest`, `GET /alerts`, `GET /alerts/active`, `GET /alerts/history`, `POST /alerts/{id}/acknowledge`, `POST /alerts/{id}/resolve` |
| Optimization & Progress | `POST /optimization/run`, `GET /optimization/latest`, `GET /progress/{weight,body-composition,metabolic,cardiovascular,summary}` |
| Import / Export & Health | `POST /import/preview`, `POST /import/commit`, `GET /export/{json,csv,pdf}`, `GET /health` |

---

## 4. Environment Variables

Copy `.env.example` to `.env` before deploying and replace every placeholder secret:

```bash
cp .env.example .env
# Generate a strong 64-character SECRET_KEY:
openssl rand -hex 32
```

| Variable | Description | Default |
|---|---|---|
| `POSTGRES_DB` | PostgreSQL database name | `physiotrack` |
| `POSTGRES_USER` | PostgreSQL user | `physiotrack` |
| `POSTGRES_PASSWORD` | **Required** strong database password | — |
| `SECRET_KEY` | **Required** JWT signing key (`openssl rand -hex 32`) | — |
| `DEFAULT_LANGUAGE` | Default UI/report language (`en` or `fr`) | `en` |
| `COOKIE_SECURE` | Set `true` when serving over HTTPS | `false` |
| `CORS_ORIGINS` | Allowed frontend origin(s), comma-separated | `http://localhost:8080` |
| `FRONTEND_PORT` | Host port mapped to the frontend Nginx container (`8080`) | `8080` |
| `BACKEND_IMAGE` | Backend image tag (for Portainer prebuilt deployment) | `physiotrack-backend:1.0.0` |
| `FRONTEND_IMAGE` | Frontend image tag (for Portainer prebuilt deployment) | `physiotrack-frontend:1.0.0` |

---

## 5. Deployment with Docker Compose (Local Build)

```bash
cp .env.example .env
# Edit .env and set SECRET_KEY and POSTGRES_PASSWORD
docker compose up -d --build
```

- Access the web application & PWA at `http://<your-server>:8080`.
- PostgreSQL (`physiotrack-db`) runs strictly on the internal `physiotrack_internal` Docker network and is **not** exposed on host ports.
- Alembic migrations execute automatically on backend startup (`RUN_MIGRATIONS=true`).

---

## 6. Deployment with Portainer

### Option A — Prebuilt Registry Images (Recommended for Portainer Web Editor)
1. Build and push both images from your workstation or CI pipeline:
   ```bash
   ./scripts/build-images.sh ghcr.io/<your-org> 1.0.0 --push
   ```
2. In Portainer, open **Stacks → Add stack**.
3. Paste the contents of [`docker-compose.portainer.yml`](./docker-compose.portainer.yml) into the **Web editor**.
4. In **Environment variables**, add:
   - `POSTGRES_PASSWORD`
   - `SECRET_KEY`
   - `BACKEND_IMAGE=ghcr.io/<your-org>/physiotrack-backend:1.0.0`
   - `FRONTEND_IMAGE=ghcr.io/<your-org>/physiotrack-frontend:1.0.0`
   - `FRONTEND_PORT=8080`
   - `COOKIE_SECURE=true` and `CORS_ORIGINS=https://physiotrack.yourdomain.com` (recommended behind Nginx Proxy Manager, Traefik, or Caddy with TLS for full PWA installation support).
5. Click **Deploy the stack**.

### Option B — Portainer Git Repository Stack
1. In Portainer, open **Stacks → Add stack → Repository**.
2. Point to your Git repository and set Compose path to `docker-compose.yml`.
3. Configure the required environment variables (`POSTGRES_PASSWORD`, `SECRET_KEY`, `CORS_ORIGINS`, etc.) and deploy.

---

## 7. Backup, Restore & Upgrade

```bash
# Backup PostgreSQL database to ./backups/physiotrack_YYYYMMDD_HHMMSS.sql.gz
./scripts/backup.sh

# Restore from a compressed SQL dump
./scripts/restore.sh ./backups/physiotrack_20260101_120000.sql.gz

# Safe upgrade
./scripts/backup.sh
docker compose pull   # or docker compose build
docker compose up -d
```

---

## 8. Local Development & Automated Tests

### Backend
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# Run automated pytest suite (scientific formulas, alerts/FSM, data quality, optimization, API workflows)
pytest backend/tests -v

# Start development API server (SQLite fallback or PostgreSQL via DATABASE_URL)
uvicorn app.main:app --app-dir backend --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev      # Vite dev server on http://localhost:5173 (proxies /api to :8000)
npm run build    # TypeScript check + production bundle + PWA manifest & service worker
```

---

## 9. Transparency & Remaining Limitations

- **HTTPS for PWA Installation**: Modern browsers (Android Chrome, iOS Safari, desktop Chromium) require HTTPS (or `localhost`) for service-worker activation and home-screen PWA installation. Deploy behind a TLS reverse proxy (Caddy, Traefik, or Nginx Proxy Manager) in production.
- **Offline Data Entry**: By clinical-safety design, offline mode caches the application shell for viewing and **blocks write mutations** until connectivity is restored rather than claiming unconfirmed medical observations are saved.
- **BIA & Anthropometric Models**: BIA measurements (e.g., RENPHO MorphoScan Base) and equations such as RFM, BAI, VAI, LAP, and Forbes (1987) carry well-documented population and hydration uncertainty; DXA/MRI and physician-ordered laboratory assays remain clinical reference standards.
- **Container Runtime Verification Note**: Backend automated tests (`pytest`) and frontend TypeScript/Vite/PWA production builds (`npm run build`) were verified directly during development; live Docker image builds and container startup should be executed on a host with an active Docker daemon.
# physiotrack
