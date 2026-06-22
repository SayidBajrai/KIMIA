# KIMIA

> **AI-Powered Chemistry Research Platform**  
> *Simulate · Analyze · Visualize · Design · Create*

KIMIA is a local-first research application for computational chemists, biologists, protein engineers, and molecular scientists. It combines protein and small-molecule workflows with a **Cursor-style research IDE** — tabbed navigation, command palette, collapsible sidebar, and an integrated AI copilot panel — all within a scientific-grade UI with full dark/light theme support.

Data is stored as JSON files under `instance/` (gitignored). There is no login or user accounts; the app runs locally with open access to all features. On first run, `instance/settings.json` is created automatically from built-in defaults when you save settings or when the settings service initializes.

---

## Table of Contents

- [Features](#features)
- [Research IDE Shell](#research-ide-shell)
- [Architecture](#architecture)
- [Data Storage](#data-storage)
- [Quick Start](#quick-start)
- [Environment Configuration](#environment-configuration)
- [Usage Guide](#usage-guide)
- [API Reference](#api-reference)
- [Keyboard Shortcuts](#keyboard-shortcuts)
- [Testing](#testing)
- [Docker Deployment](#docker-deployment)
- [CLI Commands](#cli-commands)
- [Technology Stack](#technology-stack)
- [Development](#development)
- [Roadmap](#roadmap)
- [License](#license)

---

## Features

### 1. Research IDE Shell

The entire application runs inside a **VS Code / Cursor-inspired IDE layout**:

- **Icon rail sidebar** — collapsible navigation with pinned/unpinned mode (hover to expand)
- **Tab bar** — tracks up to 12 recently visited pages in `localStorage`; close tabs individually
- **Status bar** — shows current page context; quick access to command palette and AI panel
- **Right AI copilot panel** — resizable (280–560 px), collapsible, persists width and state
- **Command palette** (`⌘K` / `Ctrl+K`) — fuzzy search across projects, proteins, and experiments plus static quick actions
- **Dark/light theme** — OS preference detection, manual toggle, persisted in `localStorage`

### 2. Molecular Workspace

Organise projects containing proteins, small molecules, experiments, and datasets. Upload **PDB**, **mmCIF**, **FASTA**, **MOL2**, and **SDF** files with drag-and-drop. Biopython-powered sequence extraction for proteins with automatic molecular weight estimation. **Batch upload** supports multi-file selection.

### 3. 3D Molecular Viewer

Embedded **NGL Viewer** (v2.4.1 via CDN) with 7 representations (cartoon, ribbon, ball+stick, spacefill, surface, licorice, backbone), 6 color schemes, background toggle, and auto-loading from uploaded PDB/mmCIF files.

### 4. Protein Analysis

**Sequence analysis:** length, molecular weight, theoretical pI, net charge, amino acid composition, secondary structure propensity (Chou-Fasman), hydrophobicity profile (Kyte-Doolittle SVG chart).

**Advanced structural analysis:** RMSD (SVD alignment), RMSF (trajectory fluctuation), contact maps (distance threshold), C-alpha coordinate extraction from PDB/mmCIF.

### 5. Protein Design

**Point mutations** with position/residue validation, original-vs-mutant display, full mutated sequence. **Variant library generation** at specified positions with all 19 possible substitutions.

### 6. AI Research Assistant

**DeepSeek** and **OpenAI-compatible** providers (DeepSeek V4 Pro/Flash, GPT-4o, custom endpoints). Available in two forms:

| Surface | Route / location | Capabilities |
|---------|------------------|--------------|
| **Full-page chat** | `/ai` | Research Q&A, sequence summarization, mutation suggestions |
| **IDE copilot panel** | Right sidebar on every page | Streaming replies, multi-chat history, context attachment, tool use |

Configurable provider, model, temperature, system prompt, and **named AI profiles** in `instance/settings.json`. API keys are stored locally and never committed to git.

**Copilot capabilities (when API key is configured):**

- **Multi-chat history** — create, switch, and delete conversations; persisted in `instance/chat_history.json`
- **Streaming replies** — token-by-token SSE rendering via `/ai/api/stream`
- **Collapsible thinking** — reasoning tokens shown in an expandable "Thoughts" panel (DeepSeek reasoning models)
- **Context attachment** — attach the current tab's path, path, and page metadata to a message
- **Tool use** — workspace inspection (`list_projects`, `list_compounds`) with approval-gated mutating actions (`create_project`, `create_compound`, `delete_compound`)
- **Auto-run toggle** — skip per-action approval prompts when enabled
- **Undo** — one-click reversal of approved mutating actions (when undo descriptors are returned)

Without an API key, the assistant runs in **stub mode** with informative placeholder responses.

### 7. Simulation Framework

Plugin-based architecture for molecular dynamics and design engines:

| Plugin | Type | Status |
|--------|------|--------|
| **OpenMM** | Python library | Validates parameters; requires optional `openmm` install |
| **GROMACS** | CLI wrapper | Validates parameters; requires GROMACS on PATH |
| **Rosetta** | CLI wrapper | Validates parameters; requires Rosetta on PATH |

Each plugin provides clear installation guidance when the engine is not available.

### 8. Experiment Tracking

Full lifecycle: create, run (with simulated progress), view results, delete. Supported types: **Analysis**, **Simulation**, **Design**, **AI Analysis**.

### 9. Teams

Create research teams and add members by name. Useful for organising collaborative work locally (no authentication required).

### 10. Chemistry Toolkit *(IDE shell + partial backend)*

Small-molecule cheminformatics routes are registered under `/chemistry/*` and render inside the IDE shell. **Full interactive UIs (JSME editor, Plotly maps, PubChem/ChEMBL forms) are planned** — current pages show integration stubs with navigation to related modules.

**Backend services already in place:**

| Service | Purpose |
|---------|---------|
| `ChemistryService` | RDKit wrapper (InChIKey generation; degrades gracefully without RDKit) |
| `CompoundService` | Compound library CRUD in `instance/data/compounds/` |

**Planned chemistry modules** (routes exist, UI pending):

- **Molecular Property Calculator** (`/chemistry/properties`) — draw or paste SMILES; descriptors, drug-likeness, 2D/3D depiction, mass spec
- **Compound Library** (`/chemistry/compounds`) — store compounds with text, SMARTS substructure, and Tanimoto similarity search
- **PubChem Import** (`/chemistry/pubchem`) — search by name, CID, or SMILES
- **AI Chemistry Lab** (`/chemistry/predict`) — reaction prediction, retrosynthesis, bioisosteres, NMR/IR, ADMET/toxicity
- **Chemical Space Explorer** (`/chemistry/space`) — 2D PCA of Morgan fingerprints (Plotly)
- **ChEMBL Bioactivity** (`/chemistry/chembl`) — IC50/Ki/Kd/EC50 lookup against biological targets

Example data loader seeds **5 compounds** (Caffeine, Aspirin, Ibuprofen, Paracetamol, Benzene) into the library when RDKit is available.

### 11. Additional Tools

- **Plotly.js** interactive charts (scatter, bar, line, heatmap) on `/visualization`
- **MSA Viewer** (`/msa`) — paste FASTA sequences, visualise alignment with colour-coded matches/mismatches
- **AlphaFold placeholder** (`/alphafold`) — sequence submission for structure prediction
- **Data export** — JSON and CSV project export at `/export/<project_id>/json` and `/export/<project_id>/csv`
- **REST API** — JSON endpoints under `/api/*` for programmatic access

---

## Research IDE Shell

```
┌──────────┬─────────────────────────────────────────────┬──────────────┐
│          │  [Tab 1] [Tab 2] [Tab 3]  [+] [⌘K] [AI]    │              │
│ Sidebar  ├─────────────────────────────────────────────┤  AI Copilot  │
│ (icon    │                                             │  Panel       │
│  rail)   │              Main editor area               │  (resizable) │
│          │              (page content)                 │              │
│          ├─────────────────────────────────────────────┤              │
│          │  KIMIA · Research IDE    context  ⌘K  AI    │              │
└──────────┴─────────────────────────────────────────────┴──────────────┘
                              ↑
                    Command palette overlay (⌘K)
```

### Sidebar sections

| Section | Items |
|---------|-------|
| **Workspace** | Dashboard, Projects |
| **Science** | Molecules, Proteins, AI Lab, Simulations |
| **Chemistry** | Compound Library, Chemical Space, ChEMBL |
| **Footer** | Settings, Theme toggle, Pin sidebar |

### Client-side modules

| File | Role |
|------|------|
| `kimia/app/static/js/ide.js` | Tab system, sidebar pin, AI panel toggle/resize, keyboard shortcuts |
| `kimia/app/static/js/command-palette.js` | Global search (`/api/search`) + static quick actions |
| `kimia/app/static/js/ai-panel.js` | Streaming copilot, chat history, context attachment |
| `kimia/app/static/js/theme.js` | Dark/light theme toggle |

### Persisted UI state (`localStorage`)

| Key | Stores |
|-----|--------|
| `kimia-ide-tabs` | Open tab list (path + title, max 12) |
| `kimia-ai-panel-collapsed` | AI panel visibility |
| `kimia-ai-panel-width` | AI panel width in pixels |
| `kimia-sidebar-pinned` | Sidebar expanded/pinned state |
| `molecular-theme` | `dark` or `light` |

---

## Architecture

```
KIMIA/
├── kimia/                              # Application package
│   ├── __init__.py                         # App factory (create_app)
│   ├── config.py                           # Dev / Prod / Test configuration
│   ├── cli.py                              # CLI commands (list-routes)
│   └── app/
│       ├── routes/                         # 18 Flask blueprints
│       │   ├── main.py                     # Dashboard, about, settings
│       │   ├── projects.py                 # Project CRUD
│       │   ├── api.py                      # REST JSON API + command palette search
│       │   ├── ai_routes.py                # AI chat, streaming, chat history
│       │   ├── protein_routes.py           # Protein upload & detail
│       │   ├── analysis_routes.py          # Sequence/structure analysis
│       │   ├── design_routes.py            # Mutations & variant libraries
│       │   ├── viewer_routes.py            # 3D NGL viewer
│       │   ├── simulation_routes.py        # Simulation plugins
│       │   ├── experiment_routes.py        # Experiment lifecycle
│       │   ├── export_routes.py            # JSON/CSV export
│       │   ├── batch_routes.py             # Multi-file upload
│       │   ├── visualization_routes.py     # Plotly charts
│       │   ├── team_routes.py              # Team management
│       │   ├── alphafold_routes.py         # Structure prediction placeholder
│       │   ├── msa_routes.py               # Multiple sequence alignment viewer
│       │   └── chemistry_routes.py         # Chemistry module routes (stubs)
│       ├── services/                       # Business logic layer
│       │   ├── storage_service.py          # JSON file persistence engine
│       │   ├── project_service.py
│       │   ├── protein_service.py
│       │   ├── experiment_service.py
│       │   ├── settings_service.py
│       │   ├── analysis_service.py
│       │   ├── protein_parser.py           # PDB/mmCIF/FASTA parsing
│       │   ├── chemistry_service.py        # RDKit wrapper
│       │   ├── compound_service.py         # Compound library CRUD
│       │   └── chat_history_service.py     # AI panel chat persistence
│       ├── models/                         # Plain Python entity classes
│       │   ├── project.py
│       │   ├── protein.py
│       │   ├── experiment.py
│       │   ├── team.py
│       │   └── compound.py
│       ├── templates/                      # Jinja2 templates (IDE shell)
│       │   ├── base.html                   # IDE layout (sidebar + tabbar + AI panel)
│       │   ├── sidebar.html
│       │   ├── tabbar.html
│       │   ├── _ai_panel.html
│       │   ├── _command_palette.html
│       │   └── …                           # Feature pages (40+ templates)
│       ├── static/
│       │   ├── css/                        # TailwindCSS (input.css → output.css)
│       │   └── js/                         # ide.js, ai-panel.js, command-palette.js, …
│       ├── simulation/
│       │   ├── engine.py
│       │   └── plugins/                    # OpenMM, GROMACS, Rosetta
│       ├── ai/
│       │   ├── assistant.py                # Provider interface + factory
│       │   ├── deepseek_provider.py        # DeepSeek / OpenAI-compatible streaming
│       │   └── tools.py                    # Copilot tool registry
│       ├── visualization/
│       └── utils/
├── sample_data/                        # Demo structures and sequences
│   ├── proteins/                       # PDB files (Lysozyme, Hemoglobin, GFP)
│   ├── sequences/                      # FASTA files
│   └── ligands/                        # SDF files (caffeine, aspirin, ibuprofen)
├── instance/                           # Runtime data (gitignored)
│   ├── settings.json                   # AI provider, port, preferences
│   ├── chat_history.json               # Copilot conversation history
│   ├── data/                           # Entity JSON files
│   └── uploads/                        # Uploaded structure files
├── load_examples.py                    # Seeds 6 showcase projects + 5 compounds
├── tests/                              # pytest + E2E Playwright tests
├── Dockerfile + docker-compose.yml     # Production deployment
├── run.py                              # Development entry point
├── setup.bat / start.bat               # Windows setup & launch scripts
├── requirements.txt
├── package.json + tailwind.config.js
└── .env.example
```

### Request flow

```
Browser → Flask Blueprint (route) → Service layer → StorageService → instance/data/<entity>/<id>.json
                                         ↓
                              AIAssistant / ChemistryService / AnalysisService
```

---

## Data Storage

All workspace data lives under `instance/` (gitignored). No database server is required.

### Directory layout

```
instance/
├── settings.json                       # Runtime configuration
├── chat_history.json                   # AI copilot conversations
├── uploads/                            # Uploaded PDB, mmCIF, FASTA, SDF, …
└── data/
    ├── projects/<uuid>.json
    ├── proteins/<uuid>.json
    ├── experiments/<uuid>.json
    ├── teams/<uuid>.json
    ├── compounds/<uuid>.json
    └── example_projects_loaded.json    # Marker written by load_examples.py
```

### Entity types

| Entity | Key fields |
|--------|------------|
| **Project** | `name`, `description`, `status`, `created_at` |
| **Protein** | `name`, `sequence`, `file_path`, `project_id`, `pdb_id`, `organism`, `molecular_weight` |
| **Experiment** | `name`, `experiment_type`, `status`, `progress`, `results`, `project_id`, `protein_id` |
| **Team** | `name`, `members[]` |
| **Compound** | `name`, `smiles`, `inchikey`, `formula`, `cas`, `pubchem_cid`, `descriptors`, `notes` |

Each record is a single JSON file named `<uuid>.json`. The `StorageService` provides generic CRUD: `create`, `get`, `list`, `update`, `delete`, and `count`.

---

## Quick Start

### Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.12+ | Required |
| Node.js | 18+ | Optional; needed to rebuild TailwindCSS |
| RDKit | 2026.3+ | Optional; enables InChIKey generation and future cheminformatics |

### Setup (Windows)

```batch
setup.bat
```

This will:

1. Create a Python virtual environment (`.venv/`)
2. Install Python dependencies from `requirements.txt`
3. Install and build TailwindCSS (if Node.js/npm is available)
4. Create `instance/` and `instance/data/` directories
5. Create `instance/settings.json` on first settings save (or copy from defaults)
6. Load **6 showcase example projects** via `load_examples.py`:
   - **Proteins:** Lysozyme, Hemoglobin, GFP
   - **Small molecules:** Caffeine, Aspirin, Ibuprofen
7. Seed **5 compounds** into the compound library (when RDKit is installed)

To reload examples manually:

```bash
python load_examples.py          # skip if already loaded
python load_examples.py --force    # replace existing examples
```

### Start

```batch
start.bat
```

Or manually:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
npm install && npm run tailwind:build   # first time / after template changes
python run.py
```

Open **http://127.0.0.1:5000/** (default port; change the `port` field in `instance/settings.json` to use another port).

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

Created automatically when settings are first saved. Default values come from `SettingsService.DEFAULT_SETTINGS`. Key fields:

| Field | Purpose | Default |
|-------|---------|---------|
| `port` | Dev server port | `5000` |
| `active_ai_profile` | Named profile key (e.g. `deepseek_v4_pro`) | — |
| `ai_profiles` | Preset provider/model/endpoint bundles | — |
| `ai_provider` | Provider name (`deepseek`, `openai`, …) | `deepseek` |
| `ai_api_key` | API key for the active profile | `""` |
| `ai_api_endpoint` | OpenAI-compatible base URL | `https://api.deepseek.com` |
| `ai_model` | Model identifier | `deepseek-chat` |
| `ai_max_tokens` | Max response tokens | `2048` |
| `ai_temperature` | Sampling temperature | `0.7` |
| `ai_system_prompt` | System prompt for chat assistants | Built-in research prompt |
| `export_include_experiments` | Include experiments in export | `true` |
| `export_include_analyses` | Include analyses in export | `true` |
| `export_format` | Default export format | `json` |

**Named AI profiles** (`ai_profiles` + `active_ai_profile`) let you switch between presets without re-entering keys. Supported presets include **DeepSeek V4 Pro**, **DeepSeek V4 Flash**, legacy DeepSeek Chat/Reasoner aliases, **OpenAI GPT-4o** / **GPT-4o mini**, and a **Custom** OpenAI-compatible slot.

AI settings can be edited in the UI under **Settings** (`/settings`); values are persisted to `instance/settings.json` (never committed to git).

---

## Usage Guide

### Workspace & projects

1. **Dashboard** — `/` shows live stats (projects, proteins, experiments) and recent projects
2. **Create a project** — Projects → New Project → enter name → Create (or `⌘K` → "New project")
3. **Upload structures** — Open project → Upload Protein → drag file (PDB, mmCIF, FASTA, MOL2, SDF) → Upload & Parse
4. **Batch upload** — `/batch` for multi-file drag-and-drop

### Protein workflows

| Task | Path |
|------|------|
| View protein detail | `/projects/<id>/proteins/<protein_id>` |
| 3D viewer | `/viewer/<project_id>/<protein_id>` |
| Sequence analysis | `/analysis/<protein_id>` |
| Point mutations | `/design/<project_id>` → Mutate |
| Variant library | `/design/<project_id>/variants` |
| Queue simulation | `/simulation/<project_id>` |

### AI assistant

| Task | How |
|------|-----|
| Full-page chat | Navigate to `/ai` or use sidebar |
| IDE copilot | Toggle with `⌘L` / `Ctrl+L`, status bar **AI** button, or tab bar sparkle icon |
| New conversation | Click **+** in copilot header or use chat selector dropdown |
| Attach page context | Click **Context** in copilot footer |
| Auto-approve actions | Enable **Auto-run** checkbox in copilot footer |
| Configure provider | Settings → enter API key → Save |

### Chemistry modules

| Module | Route | Current status |
|--------|-------|----------------|
| Molecular properties | `/chemistry/properties` | IDE stub page |
| Compound library | `/chemistry/compounds` | IDE stub page; backend CRUD ready |
| PubChem import | `/chemistry/pubchem` | IDE stub page |
| AI Chemistry Lab | `/chemistry/predict` | IDE stub page |
| Chemical space | `/chemistry/space` | IDE stub page |
| ChEMBL bioactivity | `/chemistry/chembl` | IDE stub page |

### Other

| Task | Path |
|------|------|
| MSA alignment | `/msa` |
| AlphaFold placeholder | `/alphafold` |
| Interactive charts | `/visualization` |
| Export project (JSON) | `/export/<project_id>/json` |
| Export project (CSV) | `/export/<project_id>/csv` |
| Teams | `/teams` |
| About / version | `/about` |

---

## API Reference

All JSON API routes are prefixed with `/api`. AI routes are under `/ai/api`.

### Health & search

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/api/health` | Health check (`{"status": "ok", "version": "0.1.0"}`) |
| `GET` | `/api/search?q=<query>` | Fuzzy search for command palette (min 2 chars) |

### Projects, proteins, experiments

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/api/projects` | List active projects |
| `GET` | `/api/projects/<id>` | Get single project |
| `GET` | `/api/projects/<id>/proteins` | List proteins in project |
| `GET` | `/api/proteins/<id>` | Get single protein |
| `GET` | `/api/projects/<id>/experiments` | List experiments in project |
| `GET` | `/api/experiments/<id>` | Get single experiment |
| `GET` | `/api/experiments/<id>/results` | Get experiment results payload |

### AI assistant

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/ai/api/chats` | List chat summaries + active chat id |
| `POST` | `/ai/api/chats` | Create new chat |
| `GET` | `/ai/api/chats/<id>` | Get chat with message history |
| `PUT` | `/ai/api/chats/<id>` | Update messages/title/active state |
| `DELETE` | `/ai/api/chats/<id>` | Delete chat |
| `POST` | `/ai/api/chat` | Non-streaming single-turn chat |
| `POST` | `/ai/api/summarize` | Summarize protein sequence |
| `POST` | `/ai/api/mutations` | Suggest mutations for sequence |
| `POST` | `/ai/api/stream` | SSE streaming assistant with tools |
| `POST` | `/ai/api/act` | Execute approved mutating action |
| `POST` | `/ai/api/undo` | Reverse a previous action |

### Simulation

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/simulation/api/plugins` | List available simulation plugins |

### Viewer

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/viewer/api/data/<protein_id>` | Structure data for NGL viewer |

### Analysis

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/analysis/<protein_id>/data` | Analysis results as JSON |

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `⌘K` / `Ctrl+K` | Open command palette |
| `⌘L` / `Ctrl+L` | Toggle AI copilot panel |
| `⌘1`–`⌘9` / `Ctrl+1`–`9` | Jump to sidebar item (Workspace → Settings) |

Sidebar items mapped to number keys:

| Key | Destination |
|-----|-------------|
| `1` | Workspace (dashboard) |
| `2` | Projects |
| `3` | Molecules (properties) |
| `4` | Proteins |
| `5` | AI Lab |
| `6` | Simulations |
| `7` | Compound Library |
| `8` | Chemical Space |
| `9` | Settings |

---

## Testing

### Unit tests

```bash
pytest -v          # 19 unit/smoke tests in tests/test_app.py
```

Tests cover the application factory, configuration, route rendering, settings persistence, and JSON storage — all using an isolated `TestingConfig` with automatic storage cleanup between tests.

### E2E tests (Playwright + resource monitoring)

```batch
tests\test_case.bat
```

The comprehensive E2E test suite covers **50 tests** across **13 groups**:

| Group | Tests | Description |
|-------|-------|-------------|
| 1. Page Loading | 11 | Dashboard, About, Settings, Projects, AI, 3D Viewer, Visualization, MSA, AlphaFold, Teams |
| 3. Example Projects | 4 | List & view showcase projects |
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

Multi-stage build: Node stage for TailwindCSS, Python 3.12 stage for runtime. Application data is persisted in the `kimia_data` Docker volume mounted at `/app/instance`.

> **Note:** The included `Dockerfile` currently references legacy `molecular/` paths from an earlier project name. Update `COPY` paths and the Gunicorn target to `kimia:create_app()` before building.

### Production configuration

For production, set required environment variables:

```bash
export MOLECULAR_SECRET_KEY=your-strong-secret-key
export MOLECULAR_DEBUG=false
```

Gunicorn is configured for 4 workers:

```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 "kimia:create_app()"
```

---

## CLI Commands

```bash
flask list-routes      # Display all registered URL routes
```

Requires `FLASK_APP=kimia` (set automatically by `start.bat`).

---

## Technology Stack

### Backend

| Package | Role |
|---------|------|
| **Python 3.12+** | Core runtime |
| **Flask 3.1** | Web framework with app factory pattern |
| **Gunicorn 23** | Production WSGI server |
| **python-dotenv 1.1** | Environment variable loading |
| **Werkzeug 3.1** | WSGI utilities, file uploads (500 MB max) |

### Scientific computing

| Package | Role |
|---------|------|
| **Biopython 1.84** | Sequence parsing, PDB/mmCIF handling |
| **RDKit 2026.3** | Cheminformatics (optional; graceful degradation) |
| **NumPy 1.26** | Numerical operations |
| **SciPy 1.14** | Scientific algorithms (RMSD, clustering) |
| **Matplotlib 3.9** | Static chart generation |
| **Plotly 5.24** | Interactive web charts |

### Frontend

| Package | Role |
|---------|------|
| **Jinja2 3.1** | Template engine |
| **TailwindCSS 3.4** | Utility-first CSS (IDE design tokens in `tailwind.config.js`) |
| **@tailwindcss/forms + typography** | Form and prose styling plugins |
| **Inter + JetBrains Mono** | UI and monospace fonts (Google Fonts) |
| **NGL Viewer 2.4.1** | WebGL molecular viewer (CDN) |
| **Plotly.js** | Interactive data visualization (CDN) |

### AI / ML

| Package | Role |
|---------|------|
| **OpenAI Python SDK 1.68** | DeepSeek / OpenAI-compatible chat + streaming |
| **httpx 0.28** | HTTP client (planned for web search / page fetch) |

### Storage

| Mechanism | Role |
|-----------|------|
| **JSON files** | All entity data in `instance/data/` |
| **localStorage** | IDE UI state (tabs, panel, theme) |

### Development & testing

| Package | Role |
|---------|------|
| **pytest 8.3 + pytest-cov 6.0** | Unit tests |
| **Playwright + psutil** | E2E tests with resource monitoring |
| **PyInstaller 6.11** | Desktop packaging (optional) |

---

## Development

### Project conventions

- **App factory pattern** — `kimia.create_app()` registers all blueprints and extensions
- **Service layer** — routes stay thin; business logic lives in `kimia/app/services/`
- **JSON storage** — no ORM; models are plain Python classes with `to_dict()` / `from_dict()`
- **IDE shell** — all pages extend `base.html` which provides sidebar, tabbar, AI panel, and command palette

### Rebuilding CSS

```bash
npm run tailwind:build    # one-off production build (--minify)
npm run tailwind:watch    # watch mode during development
npm run tailwind:dev      # unminified build
```

Content paths scanned by Tailwind: `kimia/app/templates/**/*.html`, `kimia/app/static/js/**/*.js`.

### Adding a new route

1. Create a blueprint in `kimia/app/routes/`
2. Register it in `kimia/__init__.py` → `create_app()`
3. Add a template extending `base.html` with `{% block page_title %}` set
4. Optionally add a sidebar link in `sidebar.html` with `data-shortcut` for keyboard navigation

### Optional simulation engines

Uncomment in `requirements.txt` and install separately:

```txt
# openmm==8.2.*
# pdbfixer==1.10
```

GROMACS and Rosetta are expected as system-level CLI tools, not pip packages.

---

## Roadmap

### Completed

- Flask app factory with 18 blueprints and service layer
- **Research IDE shell** — tab bar, icon rail sidebar, status bar, command palette, AI copilot panel
- Dashboard & project management UI
- Dark/light theme with localStorage + OS detection
- RESTful JSON API + command palette search endpoint
- Structure upload & parsing (PDB, mmCIF, FASTA, MOL2, SDF with Biopython)
- Batch upload (multi-file drag & drop)
- Sequence & structural analysis (MW, pI, composition, SS, hydrophobicity, RMSD, RMSF, contact maps)
- 3D Molecular Viewer (NGL Viewer, 7 representations, 6 colour schemes)
- Mutation design tools (point mutations, variant library)
- AI Research Assistant (DeepSeek/OpenAI with configurable provider)
- Streaming copilot with multi-chat history (`instance/chat_history.json`)
- AI tool framework with approval-gated actions and undo
- Settings system (JSON: AI keys, named profiles, export preferences)
- Simulation framework (OpenMM, GROMACS, Rosetta plugins)
- Team management (create teams, add members by name)
- Experiment tracking (create, run with progress, view results)
- Data visualization (Plotly.js interactive charts)
- MSA Viewer (FASTA alignment with colour-coded mismatches)
- AlphaFold integration placeholder
- Data export (JSON + CSV project export)
- JSON file storage engine
- Sample datasets (protein PDB/FASTA + small-molecule SDF ligands)
- Example loader: 6 showcase projects + 5 seeded compounds
- Chemistry route scaffolding + CompoundService / ChemistryService backends
- E2E test suite (Playwright with CPU/RAM/GPU monitoring)

### In progress

- [ ] Chemistry module UIs (JSME editor, descriptor calculator, compound library browser)
- [ ] PubChem / ChEMBL service integration
- [ ] AI Chemistry Lab predictions workbench
- [ ] Chemical space PCA explorer (Plotly)
- [ ] Full copilot tool suite (web search, fetch_url, compute_properties, database lookups)
- [ ] Dockerfile path update (`molecular/` → `kimia/`)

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
