# PhysioTrack

**Plateforme auto-hébergée de suivi physiologique scientifique, de composition corporelle et de santé métabolique.**

> **Documentation anglaise :** [README.md](./README.md)

> **Principe médical et avertissement :** PhysioTrack est une plateforme de suivi quantitatif informatif conçue pour compléter — **jamais remplacer** — les médecins, les examens cliniques, l'interprétation biologique ou la prise en charge médicale. Elle ne pose aucun diagnostic, ne prescrit aucun traitement et ne propose ni programme alimentaire ni coaching sportif. Son rôle est d'organiser vos observations longitudinales, d'appliquer des équations scientifiques transparentes et de produire des synthèses quantitatives bilingues utiles lors de vos consultations médicales.

---

## 1. Architecture générale

PhysioTrack repose sur une architecture trois tiers auto-hébergée, orientée confidentialité, sans aucun traceur tiers ni télémétrie externe :

- **Backend (`backend/`)** : Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, migrations Alembic, PostgreSQL 16 (`psycopg`), NumPy, SciPy, Pandas, ReportLab (rapports PDF bilingues), authentification PyJWT + bcrypt, documentation OpenAPI (`/api/v1/docs`).
- **Frontend (`frontend/`)** : React 19, TypeScript, Vite, Tailwind CSS v4, Recharts, TanStack Query, i18next (traduction complète français/anglais), Progressive Web App (`vite-plugin-pwa` avec manifeste, icônes, mise en cache Workbox de l'interface et gestion honnête du mode hors ligne bloquant toute fausse confirmation d'enregistrement).
- **Base de données (`database/`)** : PostgreSQL 16 avec volume Docker persistant (`physiotrack_pgdata`), historique chronologique immuable (aucun écrasement des mesures antérieures), suppression réversible (soft-delete), effacement complet RGPD en cascade et journal d'audit.

---

## 2. Fonctionnalités implémentées

### 2.1 Modèle de données longitudinal et provenance
- **Profil personnel** : séparation explicite entre le sexe biologique (requis par les équations scientifiques) et l'identité de genre facultative, avec historique immuable des modifications (`user_profile_history`).
- **Mesures anthropométriques** : poids, taille, tour de taille, hanches, cou, poitrine, bras, cuisse, mollet, diamètre abdominal sagittal, force de préhension et circonférences personnalisées — chaque observation conserve sa date/heure, son unité brute, sa catégorie source (`PERSONAL`, `MEDICAL`, `DEVICE`, `IMPORTED`), sa méthode, l'appareil/laboratoire, les conditions et les notes.
- **Composition corporelle** : prise en charge de la balance RENPHO MorphoScan Base (BIA), d'autres impédancemètres BIA, DXA, IRM, scanner (CT), pléthysmographie par déplacement d'air (ADP), plis cutanés et échographie ; affichage explicite des limites d'hydratation de la BIA (non équivalente à la DXA ou à l'IRM).
- **Résultats de laboratoire** : 7 panels complets (hématologie, glycémie/métabolisme, bilan lipidique, rénal, hépatique, inflammation, autres), conservation verbatim des valeurs et unités brutes du laboratoire, statut de jeûne, et distinction explicite entre **CRP standard** et **CRP ultrasensible (hs-CRP)**.
- **Informations cliniques** : diagnostics (avec états discrets `no_diagnosis_known`, `diagnosed`, `under_investigation`, `unknown`, `not_provided`), traitements médicamenteux et annotations d'événements affichées sur les courbes longitudinales.

### 2.2 Moteur de calcul scientifique (`backend/app/scientific/`)
Chaque indicateur expose sa formule exacte, les observations utilisées, les unités, les entrées manquantes, les avertissements, les limites scientifiques, le niveau de confiance et la référence bibliographique vérifiée :
- **Anthropométrie** : IMC (BMI), RTH (WHtR), RTHanches (WHR), ABSI (Krakauer & Krakauer 2012), BRI (Thomas et al. 2013), BAI (Bergman et al. 2011), RFM (Woolcott & Bergman 2018), indice de conicité (Valdez 1991), AVI (Guerrero-Romero & Rodríguez-Morán 2003), WWI (Park et al. 2018).
- **Composition corporelle** : FMI, FFMI, SMI (indexé à la taille et en %), ALMI (EWGSOP2 / Janssen).
- **Métabolique et glycémique** : HOMA-IR, QUICKI, indice TyG, LAP (Kahn 2005), VAI (Amato et al. 2010), cholestérol non-HDL, rapports TG/HDL, CT/HDL et LDL/HDL.
- **Cardiovasculaire** : pression pulsée, PAM approximative (explicitement libellée comme estimation), ESC SCORE2 (40–69 ans) et ESC SCORE2-OP (70–89 ans) avec contrôle de la région de risque européenne.

### 2.3 Référentiel scientifique vérifié (`backend/app/references/`)
18 publications primaires et recommandations internationales vérifiées (OMS, Ashwell/NICE, Krakauer, Thomas, Bergman, Woolcott, Valdez, Guerrero-Romero, Park, Schutz/GLIM, EWGSOP2, Janssen, ADA, Matthews, Katz, Simental-Mendía, Amato, Kahn, ESC/EAS, McLaughlin, PSC, ESC HTA 2024, Meaney, ESC SCORE2/SCORE2-OP 2021, KDIGO 2024, AHA/CDC hs-CRP, Forbes 1987) avec liens DOI/PMID et distinction claire entre seuils de dépistage, diagnostic, risque, traitement et recherche.

### 2.4 Moteur d'alertes à états finis (FSM), règles combinées et qualité des données
- **Machine à états finis** (`NORMAL`, `WATCH`, `ABNORMAL`, `CONCERNING`, `URGENT`, `RESOLVED`) avec journal complet des transitions (`alert_transitions`), compteur de confirmations, acquittement et résolution motivée. Une alerte ne disparaît jamais silencieusement faute de mesure récente.
- **Règles combinées sans double comptage** (cluster syndrome métabolique, dyslipidémie athérogène + adiposité centrale, dysglycémie sévère + adiposité centrale, etc.) et règles d'escalade urgente (crise hypertensive, hyperglycémie sévère, déclin rénal aigu).
- **Audit qualité sur 5 dimensions** : complétude, plausibilité, fraîcheur, homogénéité méthodologique (ex. mélange BIA/DXA) et contradictions inter-variables.

### 2.5 Optimisation personnalisée multi-objectifs (`backend/app/optimization/`)
- Construction du vecteur d'état physiologique **X** et estimation d'intervalles cibles compatibles (poids, masse grasse, préservation de la masse maigre/FFM, tour de taille) au-delà des seuils génériques d'IMC.
- Calcul d'une **frontière de Pareto multi-objectifs** arbitrant réduction d'adiposité et préservation de la masse maigre, complétée par la courbe compagnon de **Forbes (1987)** assortie de ses limites physiologiques et marges d'incertitude.

### 2.6 Analyse longitudinale, import/export et PDF bilingue
- Agrégation multipériode (`daily`, `weekly`, `monthly`, `quarterly`, `yearly`), affichage brut et lissage mobile optionnel, annotations d'événements cliniques et tableau comparatif date à date.
- **Import structuré** (CSV RENPHO MorphoScan, CSV standard, sauvegarde JSON) avec **prévisualisation et validation obligatoires** avant enregistrement.
- **Export** : sauvegarde JSON complète, archive CSV et **rapports cliniques PDF bilingues** (`?lang=fr` / `?lang=en`).
- **Contrôle RGPD** : effacement définitif du compte et de toutes les données associées (`DELETE /api/v1/users/me`).

---

## 3. Variables d'environnement

Copiez `.env.example` vers `.env` et remplacez les secrets d'exemple avant tout déploiement :

```bash
cp .env.example .env
# Générer une clé SECRET_KEY robuste (64 caractères hexadécimaux) :
openssl rand -hex 32
```

| Variable | Description | Défaut |
|---|---|---|
| `POSTGRES_DB` | Nom de la base PostgreSQL | `physiotrack` |
| `POSTGRES_USER` | Utilisateur PostgreSQL | `physiotrack` |
| `POSTGRES_PASSWORD` | **Obligatoire** — mot de passe fort | — |
| `SECRET_KEY` | **Obligatoire** — clé de signature JWT | — |
| `DEFAULT_LANGUAGE` | Langue par défaut (`fr` ou `en`) | `en` |
| `COOKIE_SECURE` | Passer à `true` derrière HTTPS | `false` |
| `CORS_ORIGINS` | Origine(s) autorisée(s), séparées par virgule | `http://localhost:8080` |
| `FRONTEND_PORT` | Port hôte exposé vers Nginx (`8080`) | `8080` |
| `BACKEND_IMAGE` | Image Docker backend (déploiement Portainer précompilé) | `physiotrack-backend:1.0.0` |
| `FRONTEND_IMAGE` | Image Docker frontend (déploiement Portainer précompilé) | `physiotrack-frontend:1.0.0` |

---

## 4. Déploiement avec Docker Compose (compilation locale)

```bash
cp .env.example .env
# Renseigner SECRET_KEY et POSTGRES_PASSWORD dans .env
docker compose up -d --build
```

- L'application web et la PWA sont accessibles sur `http://<votre-serveur>:8080`.
- PostgreSQL (`physiotrack-db`) reste isolé sur le réseau Docker interne `physiotrack_internal` sans exposition publique.
- Les migrations Alembic s'exécutent automatiquement au démarrage du backend (`RUN_MIGRATIONS=true`).

---

## 5. Déploiement avec Portainer

### Option A — Images précompilées via registre (recommandé dans l'éditeur Web Portainer)
1. Construisez et publiez les images :
   ```bash
   ./scripts/build-images.sh ghcr.io/<votre-org> 1.0.0 --push
   ```
2. Dans Portainer, ouvrez **Stacks → Add stack**.
3. Collez le contenu de [`docker-compose.portainer.yml`](./docker-compose.portainer.yml) dans le **Web editor**.
4. Dans **Environment variables**, définissez :
   - `POSTGRES_PASSWORD`
   - `SECRET_KEY`
   - `BACKEND_IMAGE=ghcr.io/<votre-org>/physiotrack-backend:1.0.0`
   - `FRONTEND_IMAGE=ghcr.io/<votre-org>/physiotrack-frontend:1.0.0`
   - `DEFAULT_LANGUAGE=fr`
   - `FRONTEND_PORT=8080`
   - `COOKIE_SECURE=true` et `CORS_ORIGINS=https://physiotrack.votredomaine.fr` (recommandé derrière un reverse proxy HTTPS tel que Caddy, Traefik ou Nginx Proxy Manager pour l'installation PWA).
5. Cliquez sur **Deploy the stack**.

### Option B — Stack Portainer depuis dépôt Git
1. Dans Portainer, ouvrez **Stacks → Add stack → Repository**.
2. Indiquez l'URL du dépôt Git et le fichier `docker-compose.yml`.
3. Ajoutez les variables d'environnement requises et déployez.

---

## 6. Sauvegarde, restauration et mise à jour

```bash
# Sauvegarde compressée PostgreSQL dans ./backups/
./scripts/backup.sh

# Restauration d'une sauvegarde
./scripts/restore.sh ./backups/physiotrack_20260101_120000.sql.gz

# Mise à jour sécurisée
./scripts/backup.sh
docker compose pull   # ou docker compose build
docker compose up -d
```

---

## 7. Développement local et tests automatisés

### Backend
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# Exécution de la suite de tests Pytest
pytest backend/tests -v

# Lancement du serveur API local
uvicorn app.main:app --app-dir backend --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev      # Serveur Vite sur http://localhost:5173 (proxy /api vers :8000)
npm run build    # Vérification TypeScript + bundle production + manifeste/SW PWA
```

---

## 8. Transparence et limites connues

- **HTTPS pour l'installation PWA** : les navigateurs mobiles et bureau exigent HTTPS (ou `localhost`) pour activer le Service Worker et proposer l'installation sur l'écran d'accueil. Placez un reverse proxy TLS devant le port `8080` en production.
- **Sécurité du mode hors ligne** : l'interface applicative reste consultable hors connexion, mais les écritures de données médicales sont volontairement bloquées tant que la synchronisation serveur n'est pas confirmée.
- **Limites méthodologiques BIA et équations** : les valeurs BIA (ex. RENPHO MorphoScan Base) et les indices estimatifs (RFM, BAI, VAI, LAP, Forbes 1987) dépendent de l'hydratation et de la population d'origine ; la DXA, l'IRM et la biologie médicale prescrite demeurent les références cliniques.
- **Note de vérification Docker** : les tests backend (`pytest`) et le build frontend/PWA (`npm run build`) ont été exécutés et validés durant le développement ; la compilation effective des images Docker et le démarrage des conteneurs doivent être exécutés sur un hôte disposant d'un démon Docker actif.
