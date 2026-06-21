# KIMIA

> **AI-Powered Chemistry Research Platform**  
> *Simulate · Analyze · Visualize · Design · Create*

KIMIA is a next-generation desktop/web application for researchers, computational chemists, biologists, protein engineers, and molecular scientists. It provides a modern, professional interface for molecular and protein simulation, analysis, visualization, design, and AI-assisted workflows — all within a clean, scientific-grade UI with full dark/light theme support.

Data is stored as JSON files in `instance/` (gitignored). No login or user accounts — the app runs locally with open access to all features. On first setup, `setup.bat` copies `settings.json.example` to `instance/settings.json`.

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

### 1. Molecular Workspace
Organise projects containing proteins, small molecules, experiments, and datasets. Upload PDB, mmCIF, FASTA, MOL2, and SDF files with drag-and-drop. Biopython-powered sequence extraction for proteins with automatic molecular weight estimation. **Batch upload** supports multi-file selection.

### 2. 3D Molecular Viewer
Embedded **NGL Viewer** (v2.4.1 via CDN) with 7 representations (cartoon, ribbon, ball+stick, spacefill, surface, licorice, backbone), 6 color schemes, background toggle, and auto-loading from uploaded PDB/mmCIF files.

### 3. Protein Analysis
**Sequence analysis:** length, molecular weight, theoretical pI, net charge, amino acid composition, secondary structure propensity (Chou-Fasman), hydrophobicity profile (Kyte-Doolittle SVG chart).

**Advanced structural analysis:** RMSD (SVD alignment), RMSF (trajectory fluctuation), contact maps (distance threshold), C-alpha coordinate extraction from PDB/mmCIF.

### 4. Protein Design
**Point mutations** with position/residue validation, original-vs-mutant display, full mutated sequence. **Variant library generation** at specified positions with all 19 possible substitutions.

### 5. AI Research Assistant
**DeepSeek** and **OpenAI-compatible** providers (DeepSeek V4 Pro/Flash, GPT-4o, custom endpoints). Research Q&A, sequence summarization, mutation suggestions. Configurable provider, model, temperature, system prompt, and **named AI profiles** in `instance/settings.json`. API keys are stored locally and never committed to git.

### 6. Simulation Framework
Plugin-based: **OpenMM** (Python), **GROMACS** (CLI), **Rosetta** (CLI). Each plugin validates parameters and provides clear installation guidance when the engine is not installed.

### 7. Experiment Tracking
Full lifecycle: create, run (with simulated progress), view results, delete. Supported types: Analysis, Simulation, Design, AI Analysis.

### 8. Dark Mode & Sidebar
Dark/light theme with OS detection and manual toggle. **Collapsible sidebar** with a dedicated **Chemistry** section (Properties, Compounds, PubChem, AI Lab, Chemical Space, ChEMBL) for maximised workspace area.

### 9. Teams
Create research teams and add members by name. Useful for organising collaborative work locally (no authentication required).

### 10. Chemistry Toolkit (RDKit)
Small-molecule cheminformatics for chemists, powered by **RDKit** (degrades gracefully if RDKit is not installed):

- **Molecular Property Calculator** — draw a structure (embedded **JSME** editor) or paste a SMILES, then get a full descriptor profile: molecular weight, exact mass, formula, LogP, TPSA, H-bond donors/acceptors, rotatable bonds, ring/aromatic-ring counts, fraction Csp³, molar refractivity, formal charge.
- **Drug-likeness** — Lipinski Rule of Five, Veber rules, and QED drug-likeness score with pass/fail badges and violation reporting.
- **2D depiction & 3D conformers** — RDKit SVG rendering plus ETKDG 3D conformer generation viewed in NGL.
- **Mass spectrometry** — monoisotopic/average mass, common adducts ([M+H]⁺, [M+Na]⁺, …), and an isotope-pattern estimate.
- **Compound Library** — store compounds (name, SMILES, InChIKey, formula, CAS, PubChem CID, notes, descriptors) with **text, substructure (SMARTS), and Tanimoto-similarity search**.
- **PubChem Import** — search PubChem by name, CID, or SMILES and import structures + properties into the library.
- **Structural alerts** — RDKit PAINS / Brenk / NIH filter catalogs flag problematic substructures.

### 11. AI Chemistry Lab
A tabbed predictions workbench that pairs the configured AI provider with locally computed RDKit descriptors (works in a stub mode without an API key):

- **Reaction prediction** — predict likely products, reaction type, and mechanism from reactants + conditions.
- **Retrosynthesis** — retrosynthetic disconnections and a forward synthesis route to a target.
- **Bioisostere generator** — bioisosteric replacement suggestions for lead optimization.
- **NMR & IR prediction** — estimated ¹H/¹³C NMR tables and diagnostic IR bands.
- **ADMET & toxicity** — estimated ADMET profile and toxicity endpoints, grounded in descriptors and structural alerts.

### 12. Chemical Space Explorer
2D PCA projection of Morgan fingerprints across the compound library, rendered with **Plotly** (colour = LogP, size = MW). Click a point to open the compound.

### 13. ChEMBL Bioactivity
Look up a compound in the EBI **ChEMBL** database and view its reported potency (IC50/Ki/Kd/EC50) against biological targets.

### 14. Floating AI Assistant
A global, **draggable and resizable** assistant window available on every page (launcher in the bottom-right):

- **Multi-chat history** — create, switch, and delete conversations; history persists in `instance/chat_history.json`.
- **Streaming replies** — responses render token-by-token as they are generated.
- **Collapsible thinking** — the model's reasoning is shown in an expandable "Thoughts" panel (when the model emits it).
- **Internet access** — the assistant can `web_search` and `fetch_url` to answer with current information and cite sources.
- **Tool use** — it can inspect your workspace (`list_projects`, `list_compounds`), run cheminformatics (`compute_properties`), and query PubChem/ChEMBL.
- **Permissioned actions with undo** — for data-changing actions (e.g. create project, create/delete compound) it asks for **approval** before running (unless you enable **Auto-run**), and every executed action gets an **Undo** button.

### 15. Additional Tools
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
│   ├── app/
│   │   ├── routes/                     # 17 Blueprints
│   │   ├── services/                   # Service layer
│   │   │   ├── storage_service.py      # JSON file persistence engine
│   │   │   ├── project_service.py
│   │   │   ├── protein_service.py
│   │   │   ├── experiment_service.py
│   │   │   ├── settings_service.py
│   │   │   ├── analysis_service.py
│   │   │   ├── chemistry_service.py    # RDKit descriptors, depiction, conformers
│   │   │   ├── compound_service.py     # Compound library CRUD + search
│   │   │   ├── pubchem_service.py      # PubChem lookup & import
│   │   │   ├── chembl_service.py       # ChEMBL bioactivity lookup
│   │   │   ├── chem_ai_service.py      # AI Chemistry Lab predictions
│   │   │   ├── chat_history_service.py # Floating assistant chat persistence
│   │   │   └── protein_parser.py
│   │   ├── models/                     # 5 plain Python classes
│   │   │   ├── project.py
│   │   │   ├── protein.py
│   │   │   ├── experiment.py
│   │   │   ├── team.py
│   │   │   └── compound.py
│   │   ├── templates/                  # 40+ Jinja2 templates
│   │   ├── static/                     # CSS (TailwindCSS), JS, SVG
│   │   ├── simulation/plugins/         # OpenMM, GROMACS, Rosetta
│   │   ├── ai/                         # Provider, tools, web search, assistant widget
│   │   └── utils/                      # File helpers
├── sample_data/                    # Demo structures and sequences
│   ├── proteins/                   # PDB files (Lysozyme, Hemoglobin, GFP)
│   ├── sequences/                  # FASTA files
│   └── ligands/                    # SDF files (caffeine, aspirin, ibuprofen)
├── load_examples.py                # Seeds 6 showcase projects
├── tests/                          # pytest + E2E Playwright tests
├── Dockerfile + docker-compose.yml # Production deployment
├── run.py, setup.bat, start.bat
├── settings.json.example           # Default settings template (copied on setup)
└── requirements.txt, package.json, tailwind.config.js
```

All workspace data is stored as individual JSON files under `instance/data/<entity_type>/<id>.json` (projects, proteins, experiments, teams, compounds). Runtime settings live in `instance/settings.json`; assistant chats in `instance/chat_history.json`. The entire `instance/` folder is gitignored.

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
3. Install and build TailwindCSS (if Node.js is available)
4. Create `instance/` and copy `settings.json.example` → `instance/settings.json` (if missing)
5. Load **6 showcase example projects**:
   - **Proteins:** Lysozyme, Hemoglobin, GFP
   - **Small molecules:** Caffeine, Aspirin, Ibuprofen

To reload examples manually:

```bash
python load_examples.py          # skip if already loaded
python load_examples.py --force  # replace existing examples
```

### Start

```batch
start.bat
```

Or manually:

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
npm install && npm run tailwind:build   # first time / after template changes
python run.py
```

Open **http://127.0.0.1:5000/** (default port from `instance/settings.json`; change the `port` field to use another port).

### Manual Setup (Linux/macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm install && npm run tailwind:build
python run.py
```

During development, run `npm run tailwind:watch` in a second terminal to rebuild CSS when templates change.

---

## Environment Configuration

### `.env` (optional)

Copy `.env.example` to `.env` and adjust Flask/runtime flags:

```env
# Flask
FLASK_APP=kimia
FLASK_ENV=development
MOLECULAR_DEBUG=true
MOLECULAR_SECRET_KEY=your-secret-key

# AI Provider (optional overrides — prefer instance/settings.json)
# AI_API_KEY=sk-your-api-key
# AI_API_ENDPOINT=https://api.deepseek.com
# AI_MODEL=deepseek-v4-pro
```

### `instance/settings.json`

Created automatically on setup from `settings.json.example`. Key fields:

| Field | Purpose |
|-------|---------|
| `port` | Dev server port (default `5000`) |
| `active_ai_profile` | Named profile to use (e.g. `deepseek_v4_pro`) |
| `ai_profiles` | Preset provider/model/endpoint bundles |
| `ai_api_key` | API key for the active profile |
| `ai_system_prompt` | System prompt for chat assistants |

Supported presets in `settings.json.example`: **DeepSeek V4 Pro**, **DeepSeek V4 Flash**, legacy DeepSeek Chat/Reasoner aliases, **OpenAI GPT-4o** / **GPT-4o mini**, and a **Custom** OpenAI-compatible slot.

AI settings can also be edited in the UI under **Settings**; values are persisted to `instance/settings.json` (never committed to git).

---

## Usage Guide

**Creating a Project:** Projects → New Project → enter name → Create

**Uploading Structures:** Open project → Upload Protein → drag file (PDB, mmCIF, FASTA, MOL2, SDF) → Upload & Parse. For multiple files, use Batch Upload.

**Viewing in 3D:** Open a protein structure → View in 3D → NGL Viewer loads automatically → change representation/colour in the controls panel.

**Analysing:** Open protein → Analyse Protein → view stats, SS propensity bars, composition grid, SVG hydrophobicity chart.

**Mutations:** Project → Design → enter position + new residue → Mutate. Or generate all variants at specified positions.

**AI Assistant (page):** Settings → enter API key → Save → open `/ai` or use the dedicated chat page → type a question. Optionally provide protein context.

**Floating AI Copilot:** Click the launcher in the bottom-right on any page. Open the chat drawer to start a new conversation or switch between saved chats. Supports streaming replies, web search, workspace tools, and approval-gated actions with undo.

**Chemistry — Properties:** Sidebar → Properties → draw in JSME or paste SMILES → compute descriptors, drug-likeness, 2D depiction, 3D conformer, and mass-spec estimates.

**Chemistry — Compound Library:** Sidebar → Compounds → add compounds manually or from PubChem → search by text, SMARTS substructure, or Tanimoto similarity.

**Chemistry — PubChem:** Sidebar → PubChem → search by name, CID, or SMILES → import structure and metadata into the library.

**Chemistry — AI Lab:** Sidebar → AI Lab → run reaction prediction, retrosynthesis, bioisostere suggestions, NMR/IR estimates, or ADMET/toxicity screens (stub mode works without an API key).

**Chemistry — Chemical Space:** Sidebar → Chemical Space → PCA map of library fingerprints (click a point to open the compound).

**Chemistry — ChEMBL:** Sidebar → ChEMBL → look up bioactivity (IC50/Ki/Kd/EC50) for a compound against reported targets.

**Simulations:** Project → Simulation → select engine + structure + parameters → Queue Simulation.

**Exporting:** Navigate to `/export/<project_id>/json` or `/export/<project_id>/csv` to download.

**Teams:** Navigate to `/teams` → New Team → add members by name.

---

## Testing

### Unit Tests

```bash
pytest -v          # 19 unit/smoke tests in tests/test_app.py
```

### E2E Tests (Playwright + resource monitoring)

```batch
tests\test_case.bat
```

The comprehensive E2E test suite covers **50 tests** across **13 groups**:

| Group | Tests | Description |
|-------|-------|-------------|
| 1. Page Loading | 11 | Dashboard, About, Settings, Projects, AI, 3D Viewer, Visualization, MSA, AlphaFold, Teams |
| 3. Example Projects | 4 | List & view showcase projects (Lysozyme, Hemoglobin, GFP, Caffeine, Aspirin, Ibuprofen) |
| 4. Proteins & Analysis | 4 | Protein listing, detail view, 3D viewer, analysis page |
| 14. 3D Viewer & Analysis | 8 | Deep tests: Lysozyme, Hemoglobin, GFP analysis + 3D viewer + NGL render check |
| 5. Hemoglobin | 3 | Project details, design/mutations, experiments |
| 6. GFP | 3 | Project details, simulation, data export |
| 7. Project CRUD | 2 | Create new project, edit project |
| 8. Teams | 2 | Create team, list teams |
| 9. Settings | 2 | Save AI settings, verify persistence |
| 10. Dark Mode | 2 | Enable dark mode, switch back to light mode |
| 11. Error Handling | 2 | 404 page, non-existent project |
| 12. API | 1 | Health endpoint |
| 13. Additional Pages | 2 | MSA Viewer, AlphaFold |
| 15. Upload Tests | 4 | Upload single PDB, batch upload 3 PDBs, upload FASTA, verify uploaded project |

Group numbering skips 2 (authentication tests were removed — the app has no login).

The test suite:
- Starts a Flask server automatically (port from `instance/settings.json`, default 5000)
- Tests example project workflows end-to-end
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

Open **http://127.0.0.1:5000/**.

Multi-stage build: Node stage for TailwindCSS, Python stage for runtime. Application data is persisted in the `kimia_data` Docker volume under `/app/instance`.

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
- **Gunicorn** — Production WSGI server
- **python-dotenv** — Environment variable loading

### Scientific Computing
- **Biopython** — Sequence parsing, PDB/mmCIF handling
- **RDKit** — Cheminformatics (descriptors, fingerprints, similarity, depiction, conformers)
- **NumPy** — Numerical operations
- **SciPy** — Scientific algorithms (RMSD, clustering)
- **Matplotlib** — Static chart generation
- **Plotly** — Interactive web charts

### Frontend
- **Jinja2** — Template engine
- **TailwindCSS** — Utility-first CSS framework (content paths: `kimia/app/templates`, `kimia/app/static/js`)
- **JSME** — Embedded 2D structure editor (Properties page)
- **NGL Viewer** — WebGL molecular viewer
- **Plotly.js** — Interactive data visualization

### AI/ML
- **OpenAI Python SDK** — DeepSeek/OpenAI-compatible chat integration
- **httpx** — HTTP client for web search and page fetch in the floating assistant

### Storage
- **JSON files** — All data persisted as JSON files in `instance/data/`

---

## Roadmap

### Completed

- Project scaffolding (Flask app factory, 17 Blueprints, services)
- Dashboard & project management UI
- Dark/light theme with localStorage + OS detection
- RESTful JSON API
- Structure upload & parsing (PDB, mmCIF, FASTA, MOL2, SDF with Biopython)
- Batch upload (multi-file drag & drop)
- Sequence & structural analysis (MW, pI, composition, SS, hydrophobicity, RMSD, RMSF, contact maps)
- 3D Molecular Viewer (NGL Viewer, 7 representations, 6 colour schemes)
- Mutation design tools (point mutations, variant library)
- AI Research Assistant (DeepSeek/OpenAI with configurable provider)
- Settings system (JSON: AI keys, export preferences)
- Simulation framework (OpenMM, GROMACS, Rosetta plugins)
- Team management (create teams, add members by name)
- Experiment tracking (create, run with progress, view results)
- Data visualization (Plotly.js interactive charts)
- MSA Viewer (FASTA alignment with colour-coded mismatches)
- AlphaFold integration placeholder
- Data export (JSON + CSV project export)
- Docker deployment (multi-stage + docker-compose)
- E2E test suite (Playwright with CPU/RAM/GPU monitoring)
- JSON file storage
- Sample datasets (protein PDB/FASTA + small-molecule SDF ligands)
- Example loader with 6 showcase projects (3 proteins + 3 small molecules) + seeded compound library
- Chemistry toolkit: RDKit molecular property calculator, drug-likeness rules, 2D/3D depiction, mass-spec estimate
- Structure editor (JSME) with SMILES/MOL conversion
- Compound library with text/substructure/similarity search
- PubChem search & import
- Structural alerts (RDKit PAINS / Brenk / NIH catalogs)
- AI Chemistry Lab: reaction prediction, retrosynthesis, NMR/IR, ADMET, toxicity, bioisosteres
- Chemical space explorer (fingerprint PCA + Plotly)
- ChEMBL bioactivity lookup
- Floating AI assistant: draggable/resizable, streaming, collapsible thinking
- Multi-chat history with persistent storage (`instance/chat_history.json`)
- AI internet access (web search + page fetch) with source citations
- AI agentic actions with per-action approval and one-click undo
- Named AI provider profiles (DeepSeek V4, OpenAI GPT-4o, custom) in settings

### Planned

- [ ] OpenMM simulation integration (live job execution)
- [ ] GROMACS job submission
- [ ] Protein-ligand docking (AutoDock Vina / Smina / Gnina)
- [ ] QM calculations (Psi4 / ORCA export)
- [ ] Chemical space UMAP projection & SAR explorer (activity cliffs, matched pairs)
- [ ] MD trajectory viewer
- [ ] Real-time simulation monitoring (WebSocket)
- [ ] Collaborative editing
- [ ] CI/CD pipeline (GitHub Actions)

---

## License

MIT License. Built for the scientific community.
