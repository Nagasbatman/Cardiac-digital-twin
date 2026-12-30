# PULSE

**PULSE** is a research-oriented cardiovascular application combining cardiac MRI analysis, tabular heart-disease risk prediction, and cardiovascular digital-twin scenario simulation. It includes a Next.js web frontend and a unified FastAPI backend.

> **Research software only:** PULSE is not a medical device and is not intended to diagnose, treat, cure, or prevent any disease. Outputs require review by qualified professionals and are not a substitute for clinical judgment.

## Features

### Cardiac MRI analysis

- Analyze cardiac MRI volumes through the web application and backend API.
- Pretrained five-fold DINOv2 ViT-B/14 segmentation ensemble and derived cardiac biomarkers.
- ACDC cardiomyopathy classification.
- Input validation for MRI dimensions and clinical data integrity.
- Pretrained segmentation weights can be downloaded; MRI training data is not needed just to run inference.

### Tabular heart-disease risk prediction

- Collect demographic, clinical, laboratory, and symptom inputs.
- Return risk predictions and contributing-feature information through the prediction interface.

### Cardiovascular digital twin

- Explore the configured prototype patient cohort and recorded observations.
- View clinical trends and parameter provenance.
- Run scenario simulations and compare results with reference baselines.
- The simulation interface communicates with a **separate CardioSim service**; it is not the same process as the PULSE API.

## Architecture

```text
Browser
  └── Next.js frontend (localhost:3000)
        └── HTTP API requests
              └── PULSE FastAPI backend (localhost:8001)
                    ├── MRI analysis
                    ├── Tabular risk prediction
                    ├── Digital-twin cohort and scenario APIs
                    └── PostgreSQL persistence

PULSE backend ── HTTP ──> CardioSim service (localhost:8000)
                           Required for live hemodynamic simulations
```

| Component | Default address | Purpose |
|---|---|---|
| Frontend | `http://localhost:3000` | Web application |
| PULSE API | `http://127.0.0.1:8001` | Unified backend |
| API docs | `http://127.0.0.1:8001/docs` | Interactive FastAPI documentation |
| CardioSim | `http://localhost:8000` | Separate ODE simulation service |

The backend also exposes `GET /api/health` and `GET /api/database/health`.

## Prerequisites

- Python 3.10 (the version specified by `environment.yml`).
- Node.js and npm compatible with the Next.js version in `frontend/package.json`.
- PostgreSQL for backend database connectivity.
- CardioSim running separately if you want to use live cardiovascular simulations.
- Pretrained MRI segmentation weights for inference. Download instructions are below; training datasets are needed only if you intend to train or evaluate on those datasets.

## Setup

### 1. Get the code

```bash
git clone https://github.com/Nagasbatman/Cardiac-digital-twin.git
cd Cardiac-digital-twin/PULSE
```

### 2. Install Python dependencies

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

Install the project's declared ML and database dependencies, plus the API runtime packages used by the backend:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-db.txt
python -m pip install fastapi uvicorn requests python-multipart
```

For running the test suite, install its test dependencies if they are not already present:

```bash
python -m pip install pytest httpx
```

The repository also includes a Conda environment definition in [environment.yml](environment.yml). Review the requirements files as well when setting up the API and database dependencies.

### 3. Get the pretrained MRI segmentation weights

You do **not** need to retrain the MRI segmentation model to use it. The pretrained five-fold ensemble is published in the [PULSE v1.0 GitHub Release](https://github.com/BRAIN-Lab-AI/PULSE/releases/tag/v1.0). From the repository root, download all five folds with the included script:

```bash
bash checkpoints/download_weights.sh
```

On Windows, run this command from Git Bash or WSL. The download is approximately 1.8 GB total. It places the files here:

```text
checkpoints/folds_vdino/
├── fold_0/best_model.pth
├── fold_1/best_model.pth
├── fold_2/best_model.pth
├── fold_3/best_model.pth
└── fold_4/best_model.pth
```

Alternatively, download `fold_0.pth` through `fold_4.pth` from the release page and save each file as `checkpoints/folds_vdino/fold_<number>/best_model.pth`. These large `.pth` files are intentionally not stored in Git; the download script fetches the published, already-trained weights.

The ACDC diagnosis classifier (`checkpoints/diagnosis_classifier.joblib`) and tabular prediction model files under `heart_tabular_module/models/` are separate from the MRI segmentation weights and are included as repository assets.

### 4. Configure PostgreSQL

The backend reads `DATABASE_URL` from the process environment or a `.env` file at the repository root. Create a local `.env` file (do not commit it) containing a connection URL for your PostgreSQL database:

```env
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE_NAME
```

Replace the placeholders with your local PostgreSQL connection details. Apply the repository's database migrations:

```bash
python -m alembic upgrade head
```

The API imports the database session during startup, so a valid `DATABASE_URL` and reachable database are required to start the backend.

### 5. Configure the frontend

From `frontend/`, create `.env.local` using the provided example:

```bash
cd frontend
```

Set the API URL in `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8001
```

Install the frontend dependencies:

```bash
npm ci
```

## Run locally

Start each service in its own terminal. Complete the setup steps above first.

### Terminal 1: PULSE backend

From the repository root, with the Python environment activated:

```bash
python api_server.py
```

The API listens on `http://127.0.0.1:8001` by default. Check its health response:

```text
http://127.0.0.1:8001/api/health
```

### Terminal 2: CardioSim (digital-twin simulations only)

CardioSim is a separate service and is not started by `api_server.py`. Install or open the CardioSim project separately and follow its own setup instructions. Configure PULSE to reach it at `http://localhost:8000`, or set `CARDIOSIM_BASE_URL` to the URL where your CardioSim instance is listening.

### Terminal 3: Frontend

From the `frontend/` directory:

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

Frontend routes include:

- `/` — cardiac MRI analysis
- `/heart-prediction` — tabular risk prediction
- `/cardiovascular-twin` — cohort exploration and simulation

## Tests and development

Run the Python tests from the repository root:

```bash
python -m pytest tests/ -v
```

The test files cover MRI validation, tabular risk rules and API behavior, cardiovascular-twin behavior, database health, persistence, and PostgreSQL integration. Database- and service-dependent tests may require PostgreSQL, environment configuration, or other services; check each test's requirements before running it.

Frontend scripts are defined in `frontend/package.json`:

```bash
cd frontend
npm run lint
npm run build
npm run start
```

`npm run start` serves the production build; run `npm run build` first.

## Data and model assets

- Pretrained five-fold MRI segmentation weights: [PULSE v1.0 GitHub Release](https://github.com/BRAIN-Lab-AI/PULSE/releases/tag/v1.0), or download using [checkpoints/download_weights.sh](checkpoints/download_weights.sh). No retraining is required to use these weights for inference.
- Dataset acquisition and expected ACDC directory layout: [docs/DATASETS.md](docs/DATASETS.md).
- Model checkpoint notes: [checkpoints/README.md](checkpoints/README.md).
- Installation, inference, and training documentation: [docs/INSTALL.md](docs/INSTALL.md), [docs/INFERENCE.md](docs/INFERENCE.md), and [docs/TRAINING.md](docs/TRAINING.md).
- Do not commit private credentials, patient data, locally downloaded datasets, or model weights unless the project's data and licensing requirements explicitly permit it.

## Configuration reference

| Variable | Default or location | Purpose |
|---|---|---|
| `DATABASE_URL` | Root `.env` or process environment | PostgreSQL connection used by the backend |
| `PULSE_HOST` | `127.0.0.1` | Backend bind host |
| `PULSE_PORT` | `8001` | Backend port |
| `CARDIOSIM_BASE_URL` | `http://localhost:8000` | URL of the separate CardioSim service |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8001` in `frontend/.env.local` | API URL used by the frontend |

Keep local environment files and credentials out of version control.

## License and citation

See [CITATION.cff](CITATION.cff) for citation metadata. Check the repository and dataset terms before using or redistributing the software, data, or model assets.
