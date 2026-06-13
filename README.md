# KIMIA

> **AI-Powered Protein Research Platform**  
> *Simulate · Analyze · Visualize · Design · Create*

KIMIA is a next-generation desktop/web application for researchers, computational biologists, chemists, protein engineers, and molecular scientists. It provides a modern, professional interface for protein simulation, analysis, visualization, design, and AI-assisted workflows — all within a clean, scientific-grade UI with full dark/light theme support.

Data is stored as JSON files in `instance/data/` — no database setup required.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Environment Configuration](#environment-configuration)
- [Usage Guide](#usage-guide)
- [Testing](#testing)
- [Docker Deployment](#docker-deployment)
- [Roadmap](#roadmap)
- [License](#license)

---

## Features

### 1. Protein Workspace
Organise projects containing proteins, experiments, and datasets. Upload PDB, mmCIF, FASTA, MOL2, SDF files with drag-and-drop. Biopython-powered sequence extraction with automatic molecular weight estimation. **Batch upload** supports multi-file selection.

### 2. 3D Molecular Viewer
Embedded **NGL Viewer** (v2.4.1 via CDN) with 7 representations (cartoon, ribbon, ball+stick, spacefill, surface, licorice, backbone), 6 color schemes, background toggle, and auto-loading from uploaded PDB/mmCIF files.

### 3. Protein Analysis
**Sequence analysis:** length, molecular weight, theoretical pI, net charge, amino acid composition, secondary structure propensity (Chou-Fasman), hydrophobicity profile (Kyte-Doolittle SVG chart).

**Advanced structural analysis:** RMSD (SVD alignment), RMSF (trajectory fluctuation), contact maps (distance threshold), C-alpha coordinate extraction from PDB/mmCIF.

### 4. Protein Design
**Point mutations** with position/residue validation, original-vs-mutant display, full mutated sequence. **Variant library generation** at specified positions with all 19 possible substitutions.

### 5. AI Research Assistant
**DeepSeek API** (OpenAI-compatible). Research Q&A, sequence summarization, mutation suggestions. Configurable provider, model, temperature, system prompt. API key stored securely in settings.json.

### 6. Simulation Framework
Plugin-based: **OpenMM** (Python), **GROMACS** (CLI), **Rosetta** (CLI). Each plugin validates parameters and provides clear installation guidance when the engine is not installed.

### 7. Experiment Tracking
Full lifecycle: create, run (with simulated progress), view results, delete. Supported types: Analysis, Simulation, Design, AI Analysis.

### 8. Dark Mode & Sidebar
Dark/light theme with OS detection and manual toggle. **Collapsible sidebar** for maximised workspace area.

### 9. User Authentication
**Flask-Login** auth with registration, login/logout, profile. **Role-based access**: admin, editor, viewer. **Teams**: create teams, add members by email, share projects.

### 10. Additional Tools
- **Plotly.js** interactive charts (scatter, bar, line, heatmap)
- **MSA Viewer** — paste FASTA sequences, visualise alignment with colour-coded matches/mismatches
- **AlphaFold placeholder** — sequence submission for structure prediction
- **Data export** — JSON and CSV project export
- **Docker deployment** — multi-stage Dockerfile + docker-compose

---

## Architecture

```
kimia/
├── kimia/                          # Application package
│   ├── __init__.py                     # App factory (create_app)
│   ├── config.py                       # Dev/Prod/Test configuration
│   ├── cli.py                          # CLI commands (list-routes)
│   ├── database/                       # No-op init_db (JSON file storage)
│   ├── app/
│   │   ├── routes/                     # 16 Blueprints, 58 routes
│   │   ├── services/                   # 8 service classes
│   │   │   ├── storage_service.py      # JSON file persistence engine
│   │   │   ├── project_service.py
│   │   │   ├── protein_service.py
│   │   │   ├── experiment_service.py
│   │   │   ├── settings_service.py
│   │   │   ├── analysis_service.py
│   │   │   └── protein_parser.py
│   │   ├── models/                     # 5 plain Python classes
│   │   │   ├── project.py
│   │   │   ├── protein.py
│   │   │   ├── experiment.py
│   │   │   ├── user.py                # Flask-Login compatible
│   │   │   └── team.py
│   │   ├── templates/                  # 30+ Jinja2 templates
│   │   ├── static/                     # CSS (TailwindCSS), JS, SVG
│   │   ├── simulation/plugins/         # OpenMM, GROMACS, Rosetta
│   │   ├── ai/                         # DeepSeek provider + factory
│   │   └── utils/                      # File helpers
├── sample_data/                    # Sample PDB, FASTA, SDF files for testing
├── tests/                          # pytest + E2E Playwright tests
├── Dockerfile + docker-compose.yml # Production deployment
├── run.py, setup.bat, start.bat
└── requirements.txt, package.json, tailwind.config.js
```

All data is stored as individual JSON files under `instance/data/<entity_type>/<id>.json`. No database server or ORM is required.

---

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 18+ (optional, for TailwindCSS)

### Setup (Windows)

```batch
setup.bat
```

This will:
1. Create a Python virtual environment
2. Install all dependencies
3. Install TailwindCSS (if Node.js is available)
4. Create the instance/data folder
5. Load 3 showcase example projects (Lysozyme, Hemoglobin, GFP)

To reload examples manually: `python load_examples.py` (use `--force` to replace existing).

### Start

```batch
start.bat
```

Or manually:

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Open **http://127.0.0.1:5111/** (development server auto-opens the browser).

### Manual Setup (Linux/macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

---

## Environment Configuration

Copy `.env.example` to `.env` and adjust:

```env
# Flask
FLASK_APP=kimia
FLASK_ENV=development
MOLECULAR_DEBUG=true
MOLECULAR_SECRET_KEY=your-secret-key

# AI Provider
# AI_API_KEY=sk-your-api-key
# AI_API_ENDPOINT=https://api.deepseek.com
```

---

## Usage Guide

**Creating a Project:** Projects -> New Project -> enter name -> Create

**Uploading Proteins:** Open project -> Upload Protein -> drag file -> Upload & Parse. For multiple files, use Batch Upload.

**Viewing in 3D:** Open protein -> View in 3D -> NGL Viewer loads automatically -> change representation/colour in controls panel.

**Analysing:** Open protein -> Analyse Protein -> view stats, SS propensity bars, composition grid, SVG hydrophobicity chart.

**Mutations:** Project -> Design -> enter position + new residue -> Mutate. Or generate all variants at specified positions.

**AI Assistant:** Settings -> enter API key -> Save -> AI Assistant sidebar -> type question. Optionally provide protein context.

**Simulations:** Project -> Simulation -> select engine + protein + parameters -> Queue Simulation.

**Exporting:** Navigate to `/export/<project_id>/json` or `/export/<project_id>/csv` to download.

**User Account:** Sign In (sidebar) -> Register -> enter details -> automatically logged in.

---

## Testing

### Unit Tests
```bash
pytest -v
```

### E2E Tests (Playwright + resource monitoring)
```batch
tests\test_case.bat
```

The comprehensive E2E test suite covers **56+ tests** across **15 groups**:

| Group | Tests | Description |
|-------|-------|-------------|
| 1. Page Loading | 11 | Dashboard, About, Settings, Projects, AI, 3D Viewer, Visualization, MSA, AlphaFold, Teams, API |
| 2. Authentication | 4 | Register (unique user), Login, Logout, Profile |
| 3. Example Projects | 4 | List & view all 3 example projects (Lysozyme, Hemoglobin, GFP) |
| 4. Proteins & Analysis | 4 | Protein listing, detail view, 3D viewer, analysis page |
| 14. 3D Viewer & Analysis | 8 | Deep tests: Lysozyme, Hemoglobin, GFP analysis + 3D viewer + NGL canvas render check |
| 5. Hemoglobin | 3 | Project details, design/mutations, experiments |
| 6. GFP | 3 | Project details, simulation, data export |
| 7. Project CRUD | 2 | Create new project, edit project |
| 8. Teams | 2 | Create team, list teams |
| 9. Settings | 2 | Save AI settings, verify persistence |
| 10. Dark Mode & Sidebar | 3 | Enable dark mode, switch back to light, sidebar collapse/expand toggle |
| 11. Error Handling | 2 | 404 page, non-existent project |
| 12. API | 1 | Health endpoint |
| 13. Additional Pages | 2 | MSA Viewer, AlphaFold |
| 15. Upload Tests | 4 | Upload single PDB, batch upload 3 PDBs, upload FASTA, verify uploaded project |

**Test credentials:** email=`test@test.com`, username=`test`, password=`123123`

The test suite:
- Starts a Flask server automatically (port 5111)
- Tests all example project workflows end-to-end
- Monitors CPU, RAM, and GPU (via nvidia-smi) every 1 second during execution
- Generates Markdown and HTML reports with Plotly resource graphs in `tests/results/`

**Prerequisites:**
```batch
pip install playwright psutil
python -m playwright install chromium
```

---

## Docker Deployment

```bash
docker-compose up --build
```

Multi-stage build: Node stage for TailwindCSS, Python stage for runtime.

### Production Configuration

For production, set required environment variables:

```bash
export MOLECULAR_SECRET_KEY=your-strong-secret-key
export MOLECULAR_DEBUG=false
```

---

## CLI Commands

```bash
flask list-routes      # Display all registered URL routes
```

---

## Technology Stack

### Backend
- **Python 3.12+** — Core runtime
- **Flask 3.1** — Web framework with app factory pattern
- **Flask-Login** — User authentication and session management
- **Gunicorn** — Production WSGI server
- **python-dotenv** — Environment variable loading

### Scientific Computing
- **Biopython** — Sequence parsing, PDB/mmCIF handling
- **NumPy** — Numerical operations
- **SciPy** — Scientific algorithms (RMSD, clustering)
- **Matplotlib** — Static chart generation
- **Plotly** — Interactive web charts

### Frontend
- **Jinja2** — Template engine
- **TailwindCSS** — Utility-first CSS framework
- **NGL Viewer** — WebGL molecular viewer
- **Plotly.js** — Interactive data visualization

### AI/ML
- **OpenAI Python SDK** — DeepSeek API integration

### Storage
- **JSON files** — All data persisted as JSON files in `instance/data/`

---

## Roadmap

### Completed

- Project scaffolding (Flask app factory, 16 Blueprints, services)
- Dashboard & project management UI
- Dark/light theme with localStorage + OS detection
- RESTful JSON API
- Protein upload & parsing (PDB, mmCIF, FASTA, MOL2, SDF with Biopython)
- Batch upload (multi-file drag & drop)
- Sequence & structural analysis (MW, pI, composition, SS, hydrophobicity, RMSD, RMSF, contact maps)
- 3D Molecular Viewer (NGL Viewer, 7 representations, 6 colour schemes)
- Mutation design tools (point mutations, variant library)
- AI Research Assistant (DeepSeek/OpenAI with configurable provider)
- Settings system (JSON: AI keys, export preferences)
- Simulation framework (OpenMM, GROMACS, Rosetta plugins)
- User authentication (register, login, logout, profile, roles)
- Team management (create teams, add members)
- Experiment tracking (create, run with progress, view results)
- Data visualization (Plotly.js interactive charts)
- MSA Viewer (FASTA alignment with colour-coded mismatches)
- AlphaFold integration placeholder
- Data export (JSON + CSV project export)
- Docker deployment (multi-stage + docker-compose)
- E2E test suite (Playwright with CPU/RAM/GPU monitoring)
- JSON file storage (no database required)

### Planned

- [x] Sample datasets for testing (PDB, FASTA, SDF files)
- [ ] OpenMM simulation integration
- [ ] GROMACS job submission
- [ ] Advanced AI workflows with LangChain
- [ ] Real-time simulation monitoring (WebSocket)
- [ ] Protein-ligand docking
- [ ] molecular dynamics trajectory viewer
- [ ] Collaborative editing
- [ ] API tokens for programmatic access
- [ ] CI/CD pipeline (GitHub Actions)

---

## License

MIT License. Built for the scientific community.
