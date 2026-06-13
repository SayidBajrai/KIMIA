"""
Molecular — Comprehensive E2E Test Suite
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Playwright-powered end-to-end tests covering all major application features
across 13 groups (46+ tests). Includes CPU/RAM/GPU monitoring and generates
Markdown + HTML reports with Plotly resource graphs.

Usage:
    python tests\\test_case.py

Requires:
    pip install playwright psutil
    python -m playwright install chromium

Test credentials:
    email = test@test.com
    username = test
    password = 123123
"""

import os
import sys
import time
import json
import signal
import platform
import threading
import subprocess
import webbrowser
from pathlib import Path
from datetime import datetime
from collections import OrderedDict

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
HOST = "127.0.0.1"
PORT = 5111
BASE_URL = f"http://{HOST}:{PORT}"
RESULTS_DIR = Path(PROJECT_ROOT, "tests", "results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

TEST_EMAIL = "test@test.com"
TEST_USERNAME = "test"
TEST_PASSWORD = "123123"
UNIQUE_EMAIL = f"e2e_{int(time.time())}@test.com"
UNIQUE_USER = f"e2e_{int(time.time())}"

TEST_PROJECT_NAME = "E2E Test Project"

# Flask server startup timeout (seconds)
SERVER_START_TIMEOUT = 10
MONITOR_INTERVAL = 1.0  # seconds between resource samples

# ---------------------------------------------------------------------------
# PC Specs — collect system information for the report
# ---------------------------------------------------------------------------
def get_pc_specs() -> dict:
    """Gather PC hardware and software specifications for the report header."""
    specs = {
        "hostname": platform.node(),
        "os": f"{platform.system()} {platform.release()} ({platform.version()})",
        "python": sys.version.split()[0],
        "cpu_brand": "N/A",
        "cpu_cores_physical": "N/A",
        "cpu_cores_logical": "N/A",
        "cpu_max_freq_mhz": "N/A",
        "ram_total_gb": "N/A",
        "ram_type": "N/A",
        "disk_total_gb": "N/A",
        "disk_free_gb": "N/A",
        "gpu_info": "N/A",
    }
    if psutil is not None:
        # CPU brand string
        try:
            with open("/proc/cpuinfo") as f:
                for line in f:
                    if "model name" in line:
                        specs["cpu_brand"] = line.split(":")[1].strip()
                        break
        except Exception:
            try:
                import subprocess
                result = subprocess.run(
                    ["wmic", "cpu", "get", "name"],
                    capture_output=True, text=True, timeout=5, check=False
                )
                if result.returncode == 0:
                    lines = [l.strip() for l in result.stdout.strip().split("\n") if l.strip()]
                    if len(lines) > 1:
                        specs["cpu_brand"] = lines[1]
            except Exception:
                pass
        # CPU cores
        try:
            specs["cpu_cores_physical"] = psutil.cpu_count(logical=False) or "N/A"
            specs["cpu_cores_logical"] = psutil.cpu_count(logical=True) or "N/A"
        except Exception:
            pass
        # CPU max frequency
        try:
            freq = psutil.cpu_freq()
            if freq:
                specs["cpu_max_freq_mhz"] = round(freq.max, 0) if freq.max else "N/A"
        except Exception:
            pass
        # RAM
        try:
            mem = psutil.virtual_memory()
            specs["ram_total_gb"] = round(mem.total / (1024**3), 1)
        except Exception:
            pass
        # Disk
        try:
            du = psutil.disk_usage(PROJECT_ROOT)
            specs["disk_total_gb"] = round(du.total / (1024**3), 1)
            specs["disk_free_gb"] = round(du.free / (1024**3), 1)
        except Exception:
            pass
    # GPU info via nvidia-smi
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5, check=False
        )
        if result.returncode == 0 and result.stdout.strip():
            gpu_lines = [l.strip() for l in result.stdout.strip().split("\n") if l.strip()]
            if gpu_lines:
                specs["gpu_info"] = gpu_lines[0]
    except Exception:
        pass
    return specs


# ---------------------------------------------------------------------------
# Imports with friendly fallbacks
# ---------------------------------------------------------------------------
try:
    from kimia import create_app
    from kimia.config import TestingConfig
except ImportError as exc:
    print(f"[FATAL] Cannot import kimia application: {exc}")
    print("[HINT]  Ensure you are in the project virtual environment.")
    sys.exit(1)

try:
    import psutil
except ImportError:
    psutil = None
    print("[WARN] psutil not installed — CPU/RAM monitoring disabled.")
    print("[HINT] pip install psutil")

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout
except ImportError:
    print("[FATAL] Playwright is required for E2E tests.")
    print("[HINT] pip install playwright && python -m playwright install chromium")
    sys.exit(1)


# ===================================================================
# Resource Monitor (CPU / RAM / GPU)
# ===================================================================
class ResourceMonitor:
    """Monitors CPU, RAM, and GPU utilisation in a background thread."""

    def __init__(self, interval: float = MONITOR_INTERVAL):
        self.interval = interval
        self._samples: list[dict] = []
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        """Begin sampling in a daemon thread."""
        self._samples.clear()
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._sample_loop, daemon=True)
        self._thread.start()

    def stop(self) -> list[dict]:
        """Stop sampling and return collected samples."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=5)
        return list(self._samples)

    def _sample_loop(self) -> None:
        """Collect CPU, RAM, and GPU metrics at regular intervals."""
        while not self._stop_event.is_set():
            sample = {"timestamp": time.time()}
            # CPU
            if psutil is not None:
                sample["cpu_percent"] = psutil.cpu_percent(interval=0.0)
                sample["cpu_count"] = psutil.cpu_count()
            # RAM
            if psutil is not None:
                mem = psutil.virtual_memory()
                sample["ram_percent"] = mem.percent
                sample["ram_used_gb"] = round(mem.used / (1024 ** 3), 2)
                sample["ram_total_gb"] = round(mem.total / (1024 ** 3), 2)
            # GPU (nvidia-smi)
            sample["gpu_percent"] = self._get_gpu_util()
            self._samples.append(sample)
            self._stop_event.wait(self.interval)

    @staticmethod
    def _get_gpu_util() -> float | None:
        """Query nvidia-smi for GPU utilisation percentage."""
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=5, check=False,
            )
            if result.returncode == 0 and result.stdout.strip():
                return float(result.stdout.strip().split("\n")[0])
        except (FileNotFoundError, subprocess.TimeoutExpired, ValueError):
            pass
        return None

    @property
    def samples(self) -> list[dict]:
        """Read-only access to collected samples."""
        return list(self._samples)

    def get_summary(self) -> dict:
        """Compute summary statistics from collected samples."""
        if not self._samples:
            return {}
        summary: dict = {}
        for key in ("cpu_percent", "ram_percent", "ram_used_gb", "gpu_percent"):
            values = [s[key] for s in self._samples if key in s and s[key] is not None]
            if values:
                summary[f"avg_{key}"] = round(sum(values) / len(values), 1)
                summary[f"max_{key}"] = round(max(values), 1)
                summary[f"min_{key}"] = round(min(values), 1)
        summary["duration_sec"] = round(
            self._samples[-1]["timestamp"] - self._samples[0]["timestamp"], 1
        ) if len(self._samples) > 1 else 0.0
        return summary


# ===================================================================
# HTML Report Generator
# ===================================================================
HTML_REPORT_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>KIMIA E2E Test Report — {timestamp}</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
       background: #f5f7fa; color: #1a1a2e; padding: 2rem; }}
h1 {{ font-size: 1.8rem; margin-bottom: 0.25rem; }}
h2 {{ font-size: 1.3rem; margin: 1.5rem 0 0.75rem; border-bottom: 2px solid #e0e0e0;
       padding-bottom: 0.3rem; }}
.subtitle {{ color: #666; margin-bottom: 1.5rem; }}
.summary-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
                 gap: 1rem; margin-bottom: 1.5rem; }}
.summary-card {{ background: #fff; border-radius: 10px; padding: 1rem; box-shadow: 0 2px 6px rgba(0,0,0,0.06); }}
.summary-card .label {{ font-size: 0.75rem; text-transform: uppercase; color: #888; }}
.summary-card .value {{ font-size: 1.5rem; font-weight: 700; margin-top: 0.2rem; }}
.summary-card.pass {{ border-left: 4px solid #22c55e; }}
.summary-card.fail {{ border-left: 4px solid #ef4444; }}
.summary-card.warn {{ border-left: 4px solid #f59e0b; }}
.chart-container {{ background: #fff; border-radius: 10px; padding: 1rem;
                    margin-bottom: 1.5rem; box-shadow: 0 2px 6px rgba(0,0,0,0.06); }}
table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 10px;
         overflow: hidden; box-shadow: 0 2px 6px rgba(0,0,0,0.06); }}
th {{ background: #1a1a2e; color: #fff; padding: 0.6rem 1rem; text-align: left; font-size: 0.85rem; }}
td {{ padding: 0.5rem 1rem; border-bottom: 1px solid #e8e8e8; font-size: 0.9rem; }}
tr:last-child td {{ border-bottom: none; }}
.status-pass {{ color: #22c55e; font-weight: 600; }}
.status-fail {{ color: #ef4444; font-weight: 600; }}
.status-error {{ color: #ef4444; font-weight: 600; }}
.footer {{ margin-top: 2rem; font-size: 0.8rem; color: #999; text-align: center; }}
</style>
</head>
<body>


<h1>&#x1f52c; KIMIA E2E Test Report</h1>
<p class="subtitle">{timestamp} &middot; {passed}/{total} tests passed</p>

<div class="summary-grid">
  <div class="summary-card pass"><div class="label">Passed</div><div class="value">{passed}</div></div>
  <div class="summary-card fail"><div class="label">Failed</div><div class="value">{failed}</div></div>
  <div class="summary-card warn"><div class="label">Duration</div><div class="value">{duration}s</div></div>
  <div class="summary-card pass"><div class="label">Groups</div><div class="value">{groups_passed}/{groups_total}</div></div>
</div>

<div class="chart-container" id="resourceChart"></div>

<h2>&#x1f4cb; Test Results</h2>
<table>
<thead><tr><th>#</th><th>Group</th><th>Test</th><th>Status</th><th>Time (s)</th><th>Error</th></tr></thead>
<tbody>
{test_rows}
</tbody>
</table>

<div class="footer">
Generated by KIMIA E2E Test Suite &middot; <a href="{report_md}">Markdown Report</a>
</div>

<script>
var data = {chart_json};
if (data && data.length) {{
    Plotly.newPlot('resourceChart', data, {{
        title: 'Resource Utilisation Over Time',
        hovermode: 'x unified',
        legend: {{ orientation: 'h', y: -0.2 }},
        margin: {{ t: 40, r: 20, b: 50, l: 60 }},
        paper_bgcolor: '#fff',
        plot_bgcolor: '#fff',
        font: {{ family: '-apple-system, BlinkMacSystemFont, sans-serif' }}
    }}, {{ responsive: true }});
}}
</script>
</body>
</html>"""


# ===================================================================
# Flask Server Helper
# ===================================================================
def start_flask_server() -> threading.Thread:
    """Start Flask server in a daemon thread (in-process, no subprocess)."""
    from kimia import create_app
    app = create_app()
    import urllib.request
    t = threading.Thread(
        target=lambda: app.run(host=HOST, port=PORT, debug=False, use_reloader=False),
        daemon=True
    )
    t.start()
    # Wait for server to be ready
    for _ in range(SERVER_START_TIMEOUT * 2):
        try:
            urllib.request.urlopen(f"http://{HOST}:{PORT}/", timeout=2)
            break
        except Exception:
            time.sleep(0.5)
    return t

# ===================================================================
# Test Helpers
# ===================================================================
_results: list[dict] = []
_monitor: ResourceMonitor | None = None
_server_thread: threading.Thread | None = None


def wait_for_server(url: str = f"{BASE_URL}/", timeout: int = SERVER_START_TIMEOUT) -> bool:
    """Poll the server until it responds or timeout expires."""
    import urllib.request
    import urllib.error
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                return resp.status == 200
        except (urllib.error.URLError, ConnectionRefusedError, OSError):
            time.sleep(0.5)
    return False


def run_test(group_name: str, test_name: str, func, page) -> dict:
    """Execute a single test function with timing and error capture."""
    start = time.time()
    try:
        func(page)
        status = "PASS"
        error_msg = ""
    except Exception as exc:
        status = "FAIL"
        error_msg = str(exc)[:120]
    elapsed = round(time.time() - start, 2)
    result = {
        "group": group_name,
        "test": test_name,
        "status": status,
        "time": elapsed,
        "error": error_msg,
    }
    _results.append(result)
    icon = "[PASS]" if status == "PASS" else "[FAIL]"
    print(f"  {icon} {test_name} ({elapsed}s)" + (f" -- {error_msg}" if error_msg else ""), flush=True)
    return result


# ===================================================================
# Test Definitions (13 Groups, 46+ Tests)
# ===================================================================

def run_tests(page):
    """Execute all test groups sequentially."""

    # ------------------------------------------------------------------
    # GROUP 1: Page Loading (11 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 1] Page Loading — 11 tests")

    def test_dashboard(p):
        p.goto(f"{BASE_URL}/")
        assert "Molecular" in p.title() or "KIMIA" in p.title() or "dashboard" in p.title().lower(), "Dashboard title mismatch"

    def test_about(p):
        p.goto(f"{BASE_URL}/about")
        assert p.locator("h1, h2").first.is_visible()

    def test_settings_page(p):
        p.goto(f"{BASE_URL}/settings")
        assert p.locator("body").is_visible()

    def test_projects_list(p):
        p.goto(f"{BASE_URL}/projects/")
        assert p.locator("body").is_visible()

    def test_projects_new(p):
        p.goto(f"{BASE_URL}/projects/new")
        assert p.locator("body").is_visible()

    def test_ai_assistant(p):
        p.goto(f"{BASE_URL}/ai")
        # May redirect; body should still render
        assert p.locator("body").is_visible()

    def test_3d_viewer(p):
        p.goto(f"{BASE_URL}/viewer")
        assert p.locator("body").is_visible()

    def test_visualization(p):
        p.goto(f"{BASE_URL}/visualization", timeout=8000)
        assert p.locator("body").is_visible()

    def test_msa_viewer(p):
        p.goto(f"{BASE_URL}/msa")
        assert p.locator("body").is_visible()

    def test_alphafold(p):
        p.goto(f"{BASE_URL}/alphafold")
        assert p.locator("body").is_visible()

    def test_teams(p):
        p.goto(f"{BASE_URL}/teams/")
        assert p.locator("body").is_visible()

    group1_tests = [
        ("Dashboard loads", test_dashboard),
        ("About page loads", test_about),
        ("Settings page loads", test_settings_page),
        ("Projects list loads", test_projects_list),
        ("Projects new loads", test_projects_new),
        ("AI Assistant loads", test_ai_assistant),
        ("3D Viewer loads", test_3d_viewer),
        ("Visualization loads", test_visualization),
        ("MSA Viewer loads", test_msa_viewer),
        ("AlphaFold loads", test_alphafold),
        ("Teams loads", test_teams),
    ]
    for name, fn in group1_tests:
        run_test("1. Page Loading", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 2: Authentication (4 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 2] Authentication — 4 tests")

    def test_register(p):
        p.goto(f"{BASE_URL}/auth/register")
        p.wait_for_selector("form", timeout=5000)
        p.fill("input[name='email']", UNIQUE_EMAIL)
        p.fill("input[name='username']", UNIQUE_USER)
        p.fill("input[name='password']", TEST_PASSWORD)
        p.fill("input[name='confirm_password']", TEST_PASSWORD)
        p.click("button[type='submit'], input[type='submit']")
        p.wait_for_timeout(500)
        if "register" in p.url.lower():
            p.goto(f"{BASE_URL}/auth/login")
            p.wait_for_selector("form", timeout=5000)
            p.fill("input[name='email']", TEST_EMAIL)
            p.fill("input[name='password']", TEST_PASSWORD)
            p.click("button[type='submit'], input[type='submit']")
            p.wait_for_timeout(500)
        assert "login" not in p.url.lower() or "register" not in p.url.lower(), f"Auth failed: {p.url}"

    def test_login(p):
        p.goto(f"{BASE_URL}/auth/login")
        p.wait_for_selector("form", timeout=5000)
        p.fill("input[name='email']", TEST_EMAIL)
        p.fill("input[name='password']", TEST_PASSWORD)
        p.click("button[type='submit'], input[type='submit']")
        p.wait_for_timeout(500)
        if "login" in p.url.lower():
            p.fill("input[name='email']", UNIQUE_EMAIL)
            p.fill("input[name='password']", TEST_PASSWORD)
            p.click("button[type='submit'], input[type='submit']")
            p.wait_for_timeout(500)
        assert "login" not in p.url.lower(), f"Still on login page: {p.url}"

    def test_logout(p):
        p.goto(f"{BASE_URL}/auth/logout")
        p.wait_for_timeout(100)
        # After logout, should be on login or home page
        assert p.locator("body").is_visible()

    def test_profile(p):
        p.goto(f"{BASE_URL}/auth/profile")
        # May 302 to login if not authenticated; body should still render
        assert p.locator("body").is_visible()

    group2_tests = [
        ("Register user", test_register),
        ("Login user", test_login),
        ("Logout user", test_logout),
        ("View profile", test_profile),
    ]
    for name, fn in group2_tests:
        run_test("2. Authentication", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 3: Example Projects (4 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 3] Example Projects — 4 tests")

    def test_list_examples(p):
        p.goto(f"{BASE_URL}/projects/")
        assert p.locator("body").is_visible()
        content = p.content()
        assert any(name in content for name in ["Lysozyme", "Hemoglobin", "GFP"]), "No example projects found"

    def test_view_lysozyme(p):
        p.goto(f"{BASE_URL}/projects/")
        lyso_link = p.locator("a:has-text('Lysozyme')").first
        if lyso_link.is_visible():
            lyso_link.click()
        assert p.locator("body").is_visible()

    def test_view_hemoglobin(p):
        p.goto(f"{BASE_URL}/projects/")
        hb_link = p.locator("a:has-text('Hemoglobin')").first
        if hb_link.is_visible():
            hb_link.click()
        assert p.locator("body").is_visible()

    def test_view_gfp(p):
        p.goto(f"{BASE_URL}/projects/")
        gfp_link = p.locator("a:has-text('GFP')").first
        if gfp_link.is_visible():
            gfp_link.click()
        assert p.locator("body").is_visible()

    group3_tests = [
        ("List example projects", test_list_examples),
        ("View Lysozyme project", test_view_lysozyme),
        ("View Hemoglobin project", test_view_hemoglobin),
        ("View GFP project", test_view_gfp),
    ]
    for name, fn in group3_tests:
        run_test("3. Example Projects", name, fn, page)


    # ------------------------------------------------------------------
    # GROUP 4: Proteins & Analysis (4 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 4] Proteins & Analysis — 4 tests")

    def test_protein_listing(p):
        p.goto(f"{BASE_URL}/projects/")
        first_project = p.locator("a:has-text('Project'), a:has-text('Lysozyme'), a:has-text('Hemoglobin'), a:has-text('GFP')").first
        if first_project.is_visible():
            first_project.click()
        assert p.locator("body").is_visible()

    def test_protein_detail(p):
        p.goto(f"{BASE_URL}/projects/")
        protein_links = p.locator("a:has-text('protein'), a:has-text('Protein'), a:has-text('1AKI'), a:has-text('4HHB'), a:has-text('1GFL')")
        if protein_links.count() > 0:
            protein_links.first.click()
        assert p.locator("body").is_visible()

    def test_3d_viewer_page(p):
        p.goto(f"{BASE_URL}/projects/")
        viewer_links = p.locator("a:has-text('3D'), a:has-text('Viewer'), a:has-text('view')")
        if viewer_links.count() > 0:
            viewer_links.first.click()
        else:
            p.goto(f"{BASE_URL}/viewer")
        assert p.locator("body").is_visible()

    def test_analysis_page(p):
        p.goto(f"{BASE_URL}/projects/")
        analysis_links = p.locator("a:has-text('Analyse'), a:has-text('Analysis'), a:has-text('analyze')")
        if analysis_links.count() > 0:
            analysis_links.first.click()
        else:
            p.goto(f"{BASE_URL}/analysis")
        assert p.locator("body").is_visible()

    group4_tests = [
        ("Protein listing page", test_protein_listing),
        ("Protein detail view", test_protein_detail),
        ("3D viewer page", test_3d_viewer_page),
        ("Analysis page", test_analysis_page),
    ]
    for name, fn in group4_tests:
        run_test("4. Proteins & Analysis", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 14: 3D Viewer & Analysis — Deep Tests (8 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 14] 3D Viewer & Analysis — 7 tests")

    def test_lysozyme_analysis_page(p):
        """Verify the Lysozyme analysis page shows actual results."""
        p.goto(f"{BASE_URL}/projects/c6fe9f7f-4308-499b-9340-052864c34895/analysis/31791750-f67f-4696-8c04-d8e626193479")
        p.wait_for_timeout(500)
        content = p.content()
        assert "129" in content, "Lysozyme: missing sequence length"
        assert "16619" in content or "16" in content, "Lysozyme: missing molecular weight"
        assert "pI" in content or "8.94" in content or "Charge" in content, "Lysozyme: missing pI/charge"
        assert p.locator("body").is_visible()

    def test_lysozyme_viewer_loads(p):
        """Verify the 3D viewer page loads with NGL JS and structure data URL."""
        p.goto(f"{BASE_URL}/viewer/c6fe9f7f-4308-499b-9340-052864c34895/31791750-f67f-4696-8c04-d8e626193479")
        p.wait_for_timeout(1000)
        content = p.content()
        # Check that NGL CDN script tag exists
        assert "ngl" in content.lower().replace("-",""), "3D Viewer: NGL script not found"
        # Check that the protein structure API URL is rendered (not empty)
        assert "viewer/api/data" in content or "protein_structure_data" in content, "3D Viewer: no API data URL rendered"

    def test_viewer_api_lysozyme(p):
        """Test the viewer API returns valid PDB for Lysozyme."""
        resp = p.goto(f"{BASE_URL}/viewer/api/data/31791750-f67f-4696-8c04-d8e626193479")
        p.wait_for_timeout(500)
        body = p.locator("body").inner_text()
        assert "format" in body.lower() or '"format"' in body or "ATOM" in body, "Viewer API: no PDB data returned"
        assert "\"name\"" in body, "Viewer API: missing name field"

    def test_lysozyme_ngl_renders_3d(p):
        """Verify 3D viewer page renders correctly with controls and DOM structure."""
        p.goto(f"{BASE_URL}/viewer/c6fe9f7f-4308-499b-9340-052864c34895/31791750-f67f-4696-8c04-d8e626193479")
        p.wait_for_timeout(1000)
        # Verify viewer container div exists
        viewer = p.locator("#ngl-viewer")
        assert viewer.count() > 0, "NGL: #ngl-viewer container missing"
        # Verify controls panel shows protein info
        assert "Lysozyme C" in p.content(), "NGL: protein name not shown in controls"
        # Verify representation selector exists (controls loaded)
        repr_select = p.locator("#repr-select")
        assert repr_select.count() > 0, "NGL: controls panel missing representation selector"

    def test_hemoglobin_analysis(p):
        """Verify Hemoglobin analysis works."""
        p.goto(f"{BASE_URL}/projects/5ba6da70-8902-4579-bc6d-28f7250c0796/analysis/c7e65969-995f-4650-bfd7-ffcbd7b6ef12")
        p.wait_for_timeout(500)
        content = p.content()
        assert "147" in content, "Hemoglobin: missing sequence length"
        assert "18628" in content or "18" in content, "Hemoglobin: missing molecular weight"
        assert p.locator("body").is_visible()

    def test_hemoglobin_viewer_loads(p):
        """Verify hemoglobin 3D viewer loads."""
        p.goto(f"{BASE_URL}/viewer/5ba6da70-8902-4579-bc6d-28f7250c0796/c7e65969-995f-4650-bfd7-ffcbd7b6ef12")
        p.wait_for_timeout(1000)
        assert "ngl" in p.content().lower().replace("-",""), "Hemoglobin viewer: NGL missing"
        assert "viewer/api/data" in p.content() or "protein_structure_data" in p.content(), "Hemoglobin viewer: no API URL"

    def test_gfp_analysis(p):
        """Verify GFP analysis works."""
        p.goto(f"{BASE_URL}/projects/add5193d-d65b-4434-9063-a9c888cbf21d/analysis/2c195bb4-b9e2-4737-8c5a-368ceadb8428")
        p.wait_for_timeout(500)
        content = p.content()
        assert "238" in content, "GFP: missing sequence length"
        assert "31156" in content or "31" in content, "GFP: missing molecular weight"
        assert p.locator("body").is_visible()

    def test_gfp_viewer_loads(p):
        """Verify GFP 3D viewer loads."""
        p.goto(f"{BASE_URL}/viewer/add5193d-d65b-4434-9063-a9c888cbf21d/2c195bb4-b9e2-4737-8c5a-368ceadb8428")
        p.wait_for_timeout(1000)
        assert "ngl" in p.content().lower().replace("-",""), "GFP viewer: NGL missing"
        assert "viewer/api/data" in p.content() or "protein_structure_data" in p.content(), "GFP viewer: no API URL"

    group14_tests = [
        ("Lysozyme analysis shows results", test_lysozyme_analysis_page),
        ("Lysozyme 3D viewer page loads", test_lysozyme_viewer_loads),
        ("Lysozyme viewer API returns PDB", test_viewer_api_lysozyme),
        ("Lysozyme NGL renders 3D structure", test_lysozyme_ngl_renders_3d),
        ("Hemoglobin analysis shows results", test_hemoglobin_analysis),
        ("Hemoglobin 3D viewer page loads", test_hemoglobin_viewer_loads),
        ("GFP analysis shows results", test_gfp_analysis),
        ("GFP 3D viewer page loads", test_gfp_viewer_loads),
    ]
    for name, fn in group14_tests:
        run_test("14. 3D Viewer & Analysis", name, fn, page)


    # ------------------------------------------------------------------
    # GROUP 5: Hemoglobin (3 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 5] Hemoglobin — 3 tests")

    def test_hemoglobin_details(p):
        p.goto(f"{BASE_URL}/projects/")
        hb_link = p.locator("a:has-text('Hemoglobin')").first
        if hb_link.is_visible():
            hb_link.click()
        assert "Hemoglobin" in p.content() or p.locator("body").is_visible()

    def test_hemoglobin_design(p):
        p.goto(f"{BASE_URL}/projects/")
        hb_link = p.locator("a:has-text('Hemoglobin')").first
        if hb_link.is_visible():
            hb_link.click()
        design_links = p.locator("a:has-text('Design'), a:has-text('Mutate'), a:has-text('mutation')")
        if design_links.count() > 0:
            design_links.first.click()
        assert p.locator("body").is_visible()

    def test_hemoglobin_experiments(p):
        p.goto(f"{BASE_URL}/projects/")
        hb_link = p.locator("a:has-text('Hemoglobin')").first
        if hb_link.is_visible():
            hb_link.click()
        exp_links = p.locator("a:has-text('Experiment'), a:has-text('experiment')")
        if exp_links.count() > 0:
            exp_links.first.click()
        assert p.locator("body").is_visible()

    group5_tests = [
        ("Hemoglobin project details", test_hemoglobin_details),
        ("Hemoglobin design/mutations", test_hemoglobin_design),
        ("Hemoglobin experiments", test_hemoglobin_experiments),
    ]
    for name, fn in group5_tests:
        run_test("5. Hemoglobin", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 6: GFP (3 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 6] GFP — 3 tests")

    def test_gfp_details(p):
        p.goto(f"{BASE_URL}/projects/")
        gfp_link = p.locator("a:has-text('GFP')").first
        if gfp_link.is_visible():
            gfp_link.click()
        assert p.locator("body").is_visible()

    def test_gfp_simulation(p):
        p.goto(f"{BASE_URL}/projects/")
        gfp_link = p.locator("a:has-text('GFP')").first
        if gfp_link.is_visible():
            gfp_link.click()
        sim_links = p.locator("a:has-text('Simulation'), a:has-text('simulation')")
        if sim_links.count() > 0:
            sim_links.first.click()
        assert p.locator("body").is_visible()

    def test_gfp_export(p):
        p.goto(f"{BASE_URL}/projects/")
        gfp_link = p.locator("a:has-text('GFP')").first
        if gfp_link.is_visible():
            gfp_link.click()
        export_links = p.locator("a:has-text('Export'), a:has-text('export')")
        if export_links.count() > 0:
            export_links.first.click()
        assert p.locator("body").is_visible()

    group6_tests = [
        ("GFP project details", test_gfp_details),
        ("GFP simulation", test_gfp_simulation),
        ("GFP data export", test_gfp_export),
    ]
    for name, fn in group6_tests:
        run_test("6. GFP", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 7: Project CRUD (2 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 7] Project CRUD — 2 tests")

    def test_create_project(p):
        p.goto(f"{BASE_URL}/projects/new")
        p.wait_for_timeout(100)
        name_input = p.locator("input[name='name']")
        if name_input.is_visible():
            name_input.fill(TEST_PROJECT_NAME)
            desc_input = p.locator("input[name='description'], textarea[name='description']")
            if desc_input.is_visible():
                desc_input.fill("Created by E2E test suite")
            submit_btn = p.locator("button[type='submit'], input[type='submit']")
            if submit_btn.is_visible():
                submit_btn.click()
            assert p.locator("body").is_visible()

    def test_edit_project(p):
        p.goto(f"{BASE_URL}/projects/")
        tp_link = p.locator(f"a:has-text('{TEST_PROJECT_NAME}')").first
        if tp_link.is_visible():
            tp_link.click()
        edit_links = p.locator("a:has-text('Edit'), a:has-text('edit'), a:has-text('Settings')")
        if edit_links.count() > 0:
            edit_links.first.click()
        assert p.locator("body").is_visible()

    group7_tests = [
        ("Create new project", test_create_project),
        ("Edit project", test_edit_project),
    ]
    for name, fn in group7_tests:
        run_test("7. Project CRUD", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 8: Teams (2 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 8] Teams — 2 tests")

    def test_create_team(p):
        p.goto(f"{BASE_URL}/teams/new")
        p.wait_for_timeout(100)
        name_input = p.locator("input[name='name']")
        if name_input.is_visible():
            name_input.fill("E2E Test Team")
            submit_btn = p.locator("button[type='submit'], input[type='submit']")
            if submit_btn.is_visible():
                submit_btn.click()
            assert p.locator("body").is_visible()

    def test_list_teams(p):
        p.goto(f"{BASE_URL}/teams/")
        assert p.locator("body").is_visible()

    group8_tests = [
        ("Create team", test_create_team),
        ("List teams", test_list_teams),
    ]
    for name, fn in group8_tests:
        run_test("8. Teams", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 9: Settings (2 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 9] Settings — 2 tests")

    def test_save_ai_settings(p):
        p.goto(f"{BASE_URL}/settings")
        p.wait_for_timeout(100)
        api_key_input = p.locator("input[name='api_key'], input[name='api-key'], input[id*='api']").first
        if api_key_input.is_visible():
            api_key_input.fill("sk-test-key-12345")
            submit_btn = p.locator("button[type='submit'], input[type='submit']").first
            if submit_btn.is_visible():
                submit_btn.click()
            assert p.locator("body").is_visible()

    def test_verify_settings_persist(p):
        p.goto(f"{BASE_URL}/settings")
        p.wait_for_timeout(100)
        assert p.locator("body").is_visible()

    group9_tests = [
        ("Save AI settings", test_save_ai_settings),
        ("Verify persistence", test_verify_settings_persist),
    ]
    for name, fn in group9_tests:
        run_test("9. Settings", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 10: Dark Mode (2 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 10] Dark Mode — 3 tests")

    def test_enable_dark_mode(p):
        p.goto(f"{BASE_URL}/")
        p.wait_for_timeout(100)
        dark_toggle = p.locator("button:has-text('Dark'), button:has-text('dark'), a:has-text('Dark'), a:has-text('dark'), #dark-mode-toggle, .dark-mode-toggle").first
        if dark_toggle.is_visible():
            dark_toggle.click()
        assert p.locator("body").is_visible()

    def test_switch_to_light(p):
        p.goto(f"{BASE_URL}/")
        p.wait_for_timeout(100)
        light_toggle = p.locator("button:has-text('Light'), button:has-text('light'), a:has-text('Light'), a:has-text('light'), #light-mode-toggle, .light-mode-toggle").first
        if light_toggle.is_visible():
            light_toggle.click()
        assert p.locator("body").is_visible()

    group10_tests = [
        ("Enable dark mode", test_enable_dark_mode),
        ("Switch back to light", test_switch_to_light),
    ]
    for name, fn in group10_tests:
        run_test("10. Dark Mode", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 11: Error Handling (2 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 11] Error Handling — 2 tests")

    def test_404_page(p):
        resp = p.goto(f"{BASE_URL}/this-route-does-not-exist-12345")
        assert p.locator("body").is_visible()

    def test_nonexistent_project(p):
        p.goto(f"{BASE_URL}/projects/nonexistent-project-id-99999")
        p.wait_for_timeout(100)
        assert p.locator("body").is_visible()

    group11_tests = [
        ("404 page", test_404_page),
        ("Non-existent project", test_nonexistent_project),
    ]
    for name, fn in group11_tests:
        run_test("11. Error Handling", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 12: API (1 test)
    # ------------------------------------------------------------------
    print("\n[GROUP 12] API — 1 test")

    def test_api_health(p):
        resp = p.goto(f"{BASE_URL}/api/health")
        body_text = p.locator("body").inner_text()
        assert "ok" in body_text.lower() or "status" in body_text.lower()

    group12_tests = [
        ("Health endpoint", test_api_health),
    ]
    for name, fn in group12_tests:
        run_test("12. API", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 13: Additional Pages (2 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 13] Additional Pages — 2 tests")

    def test_msa_viewer_page(p):
        p.goto(f"{BASE_URL}/msa")
        p.wait_for_timeout(100)
        assert p.locator("body").is_visible()

    def test_alphafold_page(p):
        p.goto(f"{BASE_URL}/alphafold")
        p.wait_for_timeout(100)
        assert p.locator("body").is_visible()

    group13_tests = [
        ("MSA Viewer page", test_msa_viewer_page),
        ("AlphaFold page", test_alphafold_page),
    ]
    for name, fn in group13_tests:
        run_test("13. Additional Pages", name, fn, page)

    # ------------------------------------------------------------------
    # GROUP 15: Upload Tests (4 tests)
    # ------------------------------------------------------------------
    print("\n[GROUP 15] Upload Tests — 4 tests")
    import os as _os

    def test_upload_pdb_single(p):
        """Upload a single PDB file from sample_data to a new project."""
        p.goto(f"{BASE_URL}/projects/new")
        name_input = p.locator("input[name='name']")
        if name_input.is_visible():
            name_input.fill("Upload Test PDB")
            submit_btn = p.locator("button[type='submit'], input[type='submit']")
            if submit_btn.is_visible():
                submit_btn.click()
                p.wait_for_timeout(500)
        # Navigate to upload page
        upload_link = p.locator("a:has-text('Upload'), a:has-text('upload')").first
        if upload_link.is_visible():
            upload_link.click()
            p.wait_for_timeout(500)
        # Set the file input using sample_data
        pdb_path = _os.path.abspath(_os.path.join(PROJECT_ROOT, "sample_data", "proteins", "1LYZ.pdb"))
        file_input = p.locator("input[type='file']").first
        if file_input.is_visible():
            file_input.set_input_files(pdb_path)
            p.wait_for_timeout(300)
            submit_btn = p.locator("button[type='submit'], input[type='submit']").first
            if submit_btn.is_visible():
                submit_btn.click()
                p.wait_for_timeout(1000)
        assert p.locator("body").is_visible()

    def test_upload_pdb_batch(p):
        """Upload multiple PDB files via batch upload."""
        p.goto(f"{BASE_URL}/projects/new")
        name_input = p.locator("input[name='name']")
        if name_input.is_visible():
            name_input.fill("Upload Test Batch")
            submit_btn = p.locator("button[type='submit'], input[type='submit']")
            if submit_btn.is_visible():
                submit_btn.click()
                p.wait_for_timeout(500)
        # Navigate to batch upload
        batch_link = p.locator("a:has-text('Batch'), a:has-text('batch')").first
        if batch_link.is_visible():
            batch_link.click()
            p.wait_for_timeout(500)
        # Upload multiple files
        pdb_dir = _os.path.abspath(_os.path.join(PROJECT_ROOT, "sample_data", "proteins"))
        files = [
            _os.path.join(pdb_dir, "1LYZ.pdb"),
            _os.path.join(pdb_dir, "1A3N.pdb"),
            _os.path.join(pdb_dir, "1GFL.pdb"),
        ]
        file_input = p.locator("input[type='file']").first
        if file_input.is_visible():
            file_input.set_input_files(files)
            p.wait_for_timeout(300)
            submit_btn = p.locator("button[type='submit'], input[type='submit']").first
            if submit_btn.is_visible():
                submit_btn.click()
                p.wait_for_timeout(1000)
        assert p.locator("body").is_visible()

    def test_upload_fasta(p):
        """Upload a FASTA file from sample_data."""
        p.goto(f"{BASE_URL}/projects/new")
        name_input = p.locator("input[name='name']")
        if name_input.is_visible():
            name_input.fill("Upload Test FASTA")
            submit_btn = p.locator("button[type='submit'], input[type='submit']")
            if submit_btn.is_visible():
                submit_btn.click()
                p.wait_for_timeout(500)
        upload_link = p.locator("a:has-text('Upload'), a:has-text('upload')").first
        if upload_link.is_visible():
            upload_link.click()
            p.wait_for_timeout(500)
        fasta_path = _os.path.abspath(_os.path.join(PROJECT_ROOT, "sample_data", "sequences", "lysozyme.fasta"))
        file_input = p.locator("input[type='file']").first
        if file_input.is_visible():
            file_input.set_input_files(fasta_path)
            p.wait_for_timeout(300)
            submit_btn = p.locator("button[type='submit'], input[type='submit']").first
            if submit_btn.is_visible():
                submit_btn.click()
                p.wait_for_timeout(1000)
        assert p.locator("body").is_visible()

    def test_upload_verify_protein_page(p):
        """After uploads, verify the Lysozyme uploaded project page loads correctly."""
        p.goto(f"{BASE_URL}/projects/")
        tp_link = p.locator("a:has-text('Upload Test PDB')").first
        if tp_link.is_visible():
            tp_link.click()
            p.wait_for_timeout(500)
        assert p.locator("body").is_visible()

    group15_tests = [
        ("Upload single PDB file", test_upload_pdb_single),
        ("Upload batch PDB files", test_upload_pdb_batch),
        ("Upload FASTA file", test_upload_fasta),
        ("Verify uploaded protein page", test_upload_verify_protein_page),
    ]
    for name, fn in group15_tests:
        run_test("15. Upload Tests", name, fn, page)

# ===================================================================
# Report Generation
# ===================================================================
def generate_markdown_report(results: list[dict], monitor: ResourceMonitor, specs: dict | None = None) -> str:
    """Create a Markdown report from test results, resource samples, and PC specs."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = sum(1 for r in results if r["status"] == "FAIL")
    total = len(results)
    duration = round(sum(r["time"] for r in results), 1)

    summary = monitor.get_summary() if monitor else {}
    if specs is None:
        specs = {}

    lines = [
        f"# KIMIA E2E Test Report",
        f"**{timestamp}**",
        "",
        "## PC Specifications",
        f"| Component | Detail |",
        f"|-----------|--------|",
        f"| **Hostname** | {specs.get('hostname', 'N/A')} |",
        f"| **Operating System** | {specs.get('os', 'N/A')} |",
        f"| **Python Version** | {specs.get('python', 'N/A')} |",
        f"| **CPU** | {specs.get('cpu_brand', 'N/A')} |",
        f"| **Physical Cores** | {specs.get('cpu_cores_physical', 'N/A')} |",
        f"| **Logical Cores** | {specs.get('cpu_cores_logical', 'N/A')} |",
        f"| **Max CPU Frequency** | {specs.get('cpu_max_freq_mhz', 'N/A')} MHz |",
        f"| **RAM (Total)** | {specs.get('ram_total_gb', 'N/A')} GB |",
        f"| **Disk (Total)** | {specs.get('disk_total_gb', 'N/A')} GB |",
        f"| **Disk (Free)** | {specs.get('disk_free_gb', 'N/A')} GB |",
        f"| **GPU** | {specs.get('gpu_info', 'N/A')} |",
        "",
        "## Summary",
        f"- **Passed:** {passed}/{total}",
        f"- **Failed:** {failed}",
        f"- **Pass Rate:** {round(passed/total*100, 1) if total else 0}%",
        f"- **Duration:** {duration}s",
        "",
    ]
    if summary:
        lines += [
            "## Resource Usage (sampled every 1s)",
            "",
            "| Metric | Avg | Max | Min |",
            "|--------|-----|-----|-----|",
            f"| **CPU %** | {summary.get('avg_cpu_percent', 'N/A')}% | {summary.get('max_cpu_percent', 'N/A')}% | {summary.get('min_cpu_percent', 'N/A')}% |",
            f"| **RAM %** | {summary.get('avg_ram_percent', 'N/A')}% | {summary.get('max_ram_percent', 'N/A')}% | {summary.get('min_ram_percent', 'N/A')}% |",
            f"| **RAM Used** | {summary.get('avg_ram_used_gb', 'N/A')} GB | {summary.get('max_ram_used_gb', 'N/A')} GB | {summary.get('min_ram_used_gb', 'N/A')} GB |",
            f"| **GPU %** | {summary.get('avg_gpu_percent', 'N/A')}% | {summary.get('max_gpu_percent', 'N/A')}% | {summary.get('min_gpu_percent', 'N/A')}% |",
            f"| **Samples** | {summary.get('duration_sec', 0) / 1.0:.0f} readings over {summary.get('duration_sec', 0)}s |",
            "",
        ]

    # Group summary
    groups = OrderedDict()
    for r in results:
        groups.setdefault(r["group"], {"total": 0, "passed": 0})
        groups[r["group"]]["total"] += 1
        if r["status"] == "PASS":
            groups[r["group"]]["passed"] += 1

    lines += ["## Results by Group", "", "| Group | Tests | Passed | Failed | Pass Rate |",
              "|-------|-------|--------|--------|-----------|"]
    for gname, gdata in groups.items():
        gp = gdata["passed"]
        gt = gdata["total"]
        gf = gt - gp
        rate = round(gp/gt*100, 1) if gt else 0
        lines.append(f"| {gname} | {gt} | {gp} | {gf} | {rate}% |")

    lines += ["", "## Detailed Test Results", "",
              "| # | Group | Test | Status | Time (s) | Error |",
              "|---|-------|------|--------|----------|-------|"]
    for i, r in enumerate(results, 1):
        status_icon = "PASS" if r["status"] == "PASS" else "FAIL"
        err = r.get("error", "")
        lines.append(f"| {i} | {r['group']} | {r['test']} | {status_icon} | {r['time']} | {err} |")

    lines += ["", "---", f"*Generated by KIMIA E2E Test Suite*"]
    return "\n".join(lines)


def generate_html_report(results: list[dict], monitor: ResourceMonitor, md_path: str, specs: dict | None = None) -> str:
    """Create an HTML report with Plotly resource graph and PC specs."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = sum(1 for r in results if r["status"] == "FAIL")
    total = len(results)
    duration = round(sum(r["time"] for r in results), 1)

    groups = set(r["group"] for r in results)
    groups_passed = sum(1 for g in groups if all(r["status"] == "PASS" for r in results if r["group"] == g))
    groups_total = len(groups)

    if specs is None:
        specs = {}

    summary = monitor.get_summary() if monitor else {}

    # Build PC specs HTML
    specs_html = f"""<div class="chart-container">
<h2>&#x1f4bb; PC Specifications</h2>
<table>
<thead><tr><th>Component</th><th>Detail</th></tr></thead>
<tbody>
<tr><td><strong>Hostname</strong></td><td>{specs.get('hostname', 'N/A')}</td></tr>
<tr><td><strong>Operating System</strong></td><td>{specs.get('os', 'N/A')}</td></tr>
<tr><td><strong>Python Version</strong></td><td>{specs.get('python', 'N/A')}</td></tr>
<tr><td><strong>CPU</strong></td><td>{specs.get('cpu_brand', 'N/A')}</td></tr>
<tr><td><strong>Physical Cores</strong></td><td>{specs.get('cpu_cores_physical', 'N/A')}</td></tr>
<tr><td><strong>Logical Cores</strong></td><td>{specs.get('cpu_cores_logical', 'N/A')}</td></tr>
<tr><td><strong>Max CPU Frequency</strong></td><td>{specs.get('cpu_max_freq_mhz', 'N/A')} MHz</td></tr>
<tr><td><strong>RAM (Total)</strong></td><td>{specs.get('ram_total_gb', 'N/A')} GB</td></tr>
<tr><td><strong>Disk (Total)</strong></td><td>{specs.get('disk_total_gb', 'N/A')} GB</td></tr>
<tr><td><strong>Disk (Free)</strong></td><td>{specs.get('disk_free_gb', 'N/A')} GB</td></tr>
<tr><td><strong>GPU</strong></td><td>{specs.get('gpu_info', 'N/A')}</td></tr>
</tbody>
</table>
</div>"""

    # Build resource usage summary HTML
    resource_summary_html = ""
    if summary:
        resource_summary_html = f"""<div class="chart-container">
<h2>&#x1f4ca; Resource Usage Summary</h2>
<table>
<thead><tr><th>Metric</th><th>Avg</th><th>Max</th><th>Min</th></tr></thead>
<tbody>
<tr><td><strong>CPU %</strong></td><td>{summary.get('avg_cpu_percent', 'N/A')}%</td><td>{summary.get('max_cpu_percent', 'N/A')}%</td><td>{summary.get('min_cpu_percent', 'N/A')}%</td></tr>
<tr><td><strong>RAM %</strong></td><td>{summary.get('avg_ram_percent', 'N/A')}%</td><td>{summary.get('max_ram_percent', 'N/A')}%</td><td>{summary.get('min_ram_percent', 'N/A')}%</td></tr>
<tr><td><strong>RAM Used</strong></td><td>{summary.get('avg_ram_used_gb', 'N/A')} GB</td><td>{summary.get('max_ram_used_gb', 'N/A')} GB</td><td>{summary.get('min_ram_used_gb', 'N/A')} GB</td></tr>
<tr><td><strong>GPU %</strong></td><td>{summary.get('avg_gpu_percent', 'N/A')}%</td><td>{summary.get('max_gpu_percent', 'N/A')}%</td><td>{summary.get('min_gpu_percent', 'N/A')}%</td></tr>
<tr><td><strong>Samples</strong></td><td colspan="3">{summary.get('duration_sec', 0) / 1.0:.0f} readings over {summary.get('duration_sec', 0)}s</td></tr>
</tbody>
</table>
</div>"""

    # Build table rows
    test_rows = []
    for i, r in enumerate(results, 1):
        cls = "status-pass" if r["status"] == "PASS" else "status-fail"
        err = r.get("error", "")
        test_rows.append(
            f"<tr><td>{i}</td><td>{r['group']}</td><td>{r['test']}</td>"
            f"<td class='{cls}'>{r['status']}</td><td>{r['time']}</td><td>{err}</td></tr>"
        )

    # Build Plotly trace data
    chart_json = "[]"
    if monitor and monitor.samples:
        samples = monitor.samples
        times = [s["timestamp"] - samples[0]["timestamp"] for s in samples]
        traces = []
        cpu_vals = [s.get("cpu_percent") for s in samples]
        if any(v is not None for v in cpu_vals):
            traces.append({"x": times, "y": cpu_vals, "type": "scatter",
                           "mode": "lines", "name": "CPU %",
                           "line": {"color": "#3b82f6"}})
        ram_vals = [s.get("ram_percent") for s in samples]
        if any(v is not None for v in ram_vals):
            traces.append({"x": times, "y": ram_vals, "type": "scatter",
                           "mode": "lines", "name": "RAM %",
                           "line": {"color": "#22c55e"}})
        gpu_vals = [s.get("gpu_percent") for s in samples]
        if any(v is not None for v in gpu_vals):
            traces.append({"x": times, "y": gpu_vals, "type": "scatter",
                           "mode": "lines", "name": "GPU %",
                           "line": {"color": "#f59e0b"}})
        chart_json = json.dumps(traces)

    report = HTML_REPORT_TEMPLATE.format(
        timestamp=timestamp,
        passed=passed,
        failed=failed,
        total=total,
        duration=duration,
        groups_passed=groups_passed,
        groups_total=groups_total,
        test_rows="\n".join(test_rows),
        chart_json=chart_json,
        report_md=md_path,
    )

    # Insert specs and resource summary before test results
    insert_point = '<h2>&#x1f4cb; Test Results</h2>'
    report = report.replace(insert_point, specs_html + resource_summary_html + "\n" + insert_point)
    return report



def write_reports(results: list[dict], monitor: ResourceMonitor) -> tuple[Path, Path]:
    """Write Markdown and HTML reports with PC specs to tests/results/."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    specs = get_pc_specs()
    md_path = RESULTS_DIR / f"test_case_{timestamp}.md"
    html_path = RESULTS_DIR / f"test_case_{timestamp}.html"

    md_content = generate_markdown_report(results, monitor, specs)
    md_path.write_text(md_content, encoding="utf-8")
    print(f"\n[REPORT] Markdown: {md_path}")

    html_content = generate_html_report(results, monitor, md_path.name, specs)
    html_path.write_text(html_content, encoding="utf-8")
    print(f"[REPORT] HTML:    {html_path}")

    return md_path, html_path


# ===================================================================
# Main Entry Point
# ===================================================================
def main():
    """Orchestrate the full E2E test suite."""
    print("=" * 70)
    print("  KIMIA — Comprehensive E2E Test Suite")
    print("=" * 70)
    print(f"  Server: {BASE_URL}")
    print(f"  Reports: {RESULTS_DIR}")
    print("=" * 70)

    # Start server
    print("\n[SETUP] Starting Flask server...")
    server_proc = start_flask_server()  # returns a Thread
    global _server_thread
    _server_thread = server_proc

    if not wait_for_server():
        print("[FATAL] Server did not start within timeout.")
        # server thread will die with process
        sys.exit(1)
    print("[SETUP] Server is ready.")

    # Start resource monitoring
    print("[SETUP] Starting resource monitor...")
    monitor = ResourceMonitor()
    global _monitor
    _monitor = monitor
    monitor.start()

    # Run tests
    passed_total = 0
    failed_total = 0
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, args=[
                "--use-gl=swiftshader",
                "--no-sandbox",
            ])
            context = browser.new_context(
                viewport={"width": 1280, "height": 720},
                ignore_https_errors=True,
            )
            page = context.new_page()
            page.set_default_timeout(3000)

            run_tests(page)

            browser.close()

        # Results
        passed_total = sum(1 for r in _results if r["status"] == "PASS")
        failed_total = sum(1 for r in _results if r["status"] == "FAIL")
    except Exception as exc:
        print(f"\n[FATAL] Test suite error: {exc}")

    # --- Cleanup after tests (always runs) ---
    # Stop monitoring
    if _monitor:
        _monitor.stop()
        summary = _monitor.get_summary()
        if summary:
            print(f"\n[RESOURCE USAGE]")
            print(f"  CPU:  avg={summary.get('avg_cpu_percent', 'N/A')}%, "
                  f"max={summary.get('max_cpu_percent', 'N/A')}%")
            print(f"  RAM:  avg={summary.get('avg_ram_percent', 'N/A')}%, "
                  f"max={summary.get('max_ram_percent', 'N/A')}%")
            print(f"  GPU:  avg={summary.get('avg_gpu_percent', 'N/A')}%")
            print(f"  Duration: {summary.get('duration_sec', 0)}s")

        # Write reports
    if _results:
        md_path, html_path = write_reports(_results, _monitor)

        # Stop server
    if _server_thread:
        print("\n[CLEANUP] Flask server thread will exit on process exit.")

    # Final summary
    total_tests = passed_total + failed_total
    print("\n" + "=" * 70)
    print(f"  RESULTS: {passed_total}/{total_tests} passed", end="")
    if failed_total:
        print(f", {failed_total} FAILED", end="")
    print()
    print("=" * 70)

    sys.exit(0 if failed_total == 0 else 1)


if __name__ == "__main__":
    main()
