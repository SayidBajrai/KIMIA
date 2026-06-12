#!/usr/bin/env python3
"""
Molecular — Comprehensive E2E Test Suite
=========================================

Tests ALL features end-to-end using Playwright (Chromium).
Monitors CPU, RAM, and GPU every 1 second during test execution.
Generates:
  - result_test_case_{datetime}.md  (Markdown report)
  - result_test_case.html           (HTML report with Plotly graphs)
"""

import os
import sys
import json
import time
import datetime
import threading
from pathlib import Path

# Ensure we're in the project root
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import psutil
from playwright.sync_api import sync_playwright

# ============================================================================
# Configuration
# ============================================================================
BASE_URL = "http://127.0.0.1:5000"
TIMESTAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
RESULTS_DIR = Path("test_results")
RESULTS_DIR.mkdir(exist_ok=True)

MD_FILE = RESULTS_DIR / f"result_test_case_{TIMESTAMP}.md"
HTML_FILE = RESULTS_DIR / f"result_test_case_{TIMESTAMP}.html"

# ============================================================================
# System Resource Monitor
# ============================================================================
class ResourceMonitor:
    """Monitors CPU, RAM, GPU usage every second in a background thread."""

    def __init__(self, interval: float = 1.0):
        self.interval = interval
        self.running = False
        self.thread: threading.Thread | None = None
        self.readings: list[dict] = []
        self._gpu_available = False
        self._check_gpu()

    def _check_gpu(self):
        try:
            import subprocess
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=5
            )
            self._gpu_available = result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self._gpu_available = False

    def _monitor(self):
        while self.running:
            cpu_percent = psutil.cpu_percent(interval=0.5)
            ram = psutil.virtual_memory()
            reading = {
                "timestamp": time.time(),
                "cpu_percent": cpu_percent,
                "ram_percent": ram.percent,
                "ram_used_gb": round(ram.used / (1024**3), 2),
                "ram_total_gb": round(ram.total / (1024**3), 2),
            }
            if self._gpu_available:
                try:
                    import subprocess
                    result = subprocess.run(
                        ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used",
                         "--format=csv,noheader,nounits"],
                        capture_output=True, text=True, timeout=2
                    )
                    if result.returncode == 0:
                        parts = result.stdout.strip().split(",")
                        if len(parts) >= 2:
                            reading["gpu_percent"] = float(parts[0].strip())
                            reading["gpu_memory_mb"] = float(parts[1].strip())
                except Exception:
                    pass
            self.readings.append(reading)
            time.sleep(max(0, self.interval - 0.5))

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._monitor, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=3)

    def get_summary(self) -> dict:
        if not self.readings:
            return {}
        cpu_vals = [r["cpu_percent"] for r in self.readings]
        ram_vals = [r["ram_percent"] for r in self.readings]
        return {
            "duration_sec": round(self.readings[-1]["timestamp"] - self.readings[0]["timestamp"], 1) if len(self.readings) > 1 else 0,
            "samples": len(self.readings),
            "cpu_avg": round(sum(cpu_vals) / len(cpu_vals), 1),
            "cpu_max": round(max(cpu_vals), 1),
            "cpu_min": round(min(cpu_vals), 1),
            "ram_avg": round(sum(ram_vals) / len(ram_vals), 1),
            "ram_max": round(max(ram_vals), 1),
            "ram_used_gb": self.readings[-1].get("ram_used_gb", 0),
            "gpu_available": self._gpu_available,
        }


# ============================================================================
# HTML Report Generator
# ============================================================================
def generate_html_report(results: list[dict], monitor: ResourceMonitor) -> str:
    summary = monitor.get_summary()

    # Generate Plotly graph data
    timestamps = [r["timestamp"] - monitor.readings[0]["timestamp"] for r in monitor.readings]
    cpu_data = [r["cpu_percent"] for r in monitor.readings]
    ram_data = [r["ram_percent"] for r in monitor.readings]
    gpu_data = [r.get("gpu_percent", None) for r in monitor.readings] if monitor._gpu_available else []

    total = len(results)
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = sum(1 for r in results if r["status"] == "FAIL")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Molecular Test Report - {TIMESTAMP}</title>
<script src="https://cdn.plot.ly/plotly-3.0.1.min.js"></script>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: -apple-system, sans-serif; background: #0f172a; color: #e2e8f0; padding: 2rem; }}
h1 {{ font-size: 1.8rem; margin-bottom: 0.5rem; }}
h2 {{ font-size: 1.3rem; margin: 1.5rem 0 0.5rem; }}
.summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 1rem; margin: 1rem 0 2rem; }}
.stat-card {{ background: #1e293b; border-radius: 12px; padding: 1rem; text-align: center; }}
.stat-card .value {{ font-size: 1.8rem; font-weight: 700; }}
.stat-card .label {{ font-size: 0.75rem; color: #94a3b8; margin-top: 0.25rem; }}
.pass {{ color: #22c55e; }}
.fail {{ color: #ef4444; }}
.warn {{ color: #f59e0b; }}
table {{ width: 100%; border-collapse: collapse; margin: 1rem 0; }}
th, td {{ text-align: left; padding: 0.6rem 0.8rem; border-bottom: 1px solid #1e293b; }}
th {{ color: #94a3b8; font-weight: 600; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; }}
td {{ font-size: 0.9rem; }}
.chart {{ background: #1e293b; border-radius: 12px; padding: 1rem; margin: 1rem 0; }}
.status-badge {{ display: inline-block; padding: 0.15rem 0.6rem; border-radius: 999px; font-size: 0.75rem; font-weight: 600; }}
.status-PASS {{ background: #22c55e20; color: #22c55e; }}
.status-FAIL {{ background: #ef444420; color: #ef4444; }}
</style>
</head>
<body>
<h1>Molecular - E2E Test Report</h1>
<p style="color:#94a3b8;">{TIMESTAMP} | {total} tests</p>

<div class="summary">
  <div class="stat-card"><div class="value pass">{passed}</div><div class="label">Passed</div></div>
  <div class="stat-card"><div class="value fail">{failed}</div><div class="label">Failed</div></div>
  <div class="stat-card"><div class="value">{total}</div><div class="label">Total</div></div>
  <div class="stat-card"><div class="value">{round(passed/total*100,1) if total else 0}%</div><div class="label">Pass Rate</div></div>
  <div class="stat-card"><div class="value">{summary.get('cpu_avg',0)}%</div><div class="label">Avg CPU</div></div>
  <div class="stat-card"><div class="value">{summary.get('ram_avg',0)}%</div><div class="label">Avg RAM</div></div>
  <div class="stat-card"><div class="value">{summary.get('duration_sec',0)}s</div><div class="label">Duration</div></div>
</div>

<div class="chart" id="resource-chart"></div>
<script>
var trace1 = {{
  x: {json.dumps(timestamps)},
  y: {json.dumps(cpu_data)},
  mode: 'lines', name: 'CPU %', line: {{color: '#6366f1', width: 2}}
}};
var trace2 = {{
  x: {json.dumps(timestamps)},
  y: {json.dumps(ram_data)},
  mode: 'lines', name: 'RAM %', line: {{color: '#22c55e', width: 2}}
}};
var data = [trace1, trace2];
"""

    if gpu_data:
        html += f"""
var trace3 = {{
  x: {json.dumps(timestamps)},
  y: {json.dumps([g for g in gpu_data if g is not None])},
  mode: 'lines', name: 'GPU %', line: {{color: '#f59e0b', width: 2}}
}};
data.push(trace3);
"""

    html += """
var layout = {
  title: 'System Resources During Tests',
  paper_bgcolor: '#1e293b', plot_bgcolor: '#1e293b',
  font: {color: '#e2e8f0'}, margin: {t: 40, r: 20, b: 40, l: 50},
  xaxis: {title: 'Time (s)', gridcolor: '#334155'},
  yaxis: {title: 'Usage %', gridcolor: '#334155', range: [0, 100]},
  legend: {orientation: 'h', y: 1.1}
};
Plotly.newPlot('resource-chart', data, layout, {responsive: true});
</script>

<h2>Test Results</h2>
<table>
<thead><tr><th>#</th><th>Test</th><th>Status</th><th>Duration</th><th>Error</th></tr></thead>
<tbody>
"""

    for i, r in enumerate(results, 1):
        err = (r.get("error", "") or "")[:80]
        html += f"""<tr>
  <td>{i}</td>
  <td>{r['name']}</td>
  <td><span class="status-badge status-{r['status']}">{r['status']}</span></td>
  <td>{r.get('duration', 0)}s</td>
  <td style="color:#ef4444;font-size:0.8rem;">{err}</td>
</tr>
"""

    html += """</tbody></table></body></html>"""
    return html


# ============================================================================
# Helper: start Flask server
# ============================================================================
def start_flask():
    import subprocess
    env = os.environ.copy()
    env["FLASK_APP"] = "molecular"
    env["MOLECULAR_DEBUG"] = "false"
    proc = subprocess.Popen(
        [sys.executable, "-m", "flask", "run", "--port", "5000"],
        cwd=os.getcwd(), env=env,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    time.sleep(3)  # Wait for server
    return proc


# ============================================================================
# Main Test Runner
# ============================================================================
def run_tests():
    results = []
    monitor = ResourceMonitor()
    flask_proc = None

    # Start Flask
    print("Starting Flask server...")
    flask_proc = start_flask()
    monitor.start()

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1280, "height": 800})
            page = context.new_page()

            # ================================================================
            # TEST GROUP 1: Page Loading & Basic Routes
            # ================================================================
            print("\n=== Page Loading Tests ===")

            tests = [
                ("Dashboard loads", "/", lambda p: p.wait_for_selector("text=Molecular", timeout=5000)),
                ("About page", "/about", lambda p: p.wait_for_selector("text=Version", timeout=5000)),
                ("Settings page", "/settings", lambda p: p.wait_for_selector("text=AI Research Assistant", timeout=5000)),
                ("Projects list", "/projects/", lambda p: p.wait_for_selector("text=Projects", timeout=5000)),
                ("AI Chat", "/ai/", lambda p: p.wait_for_selector("text=AI Research Assistant", timeout=5000)),
                ("Viewer", "/viewer/", lambda p: p.wait_for_selector("text=3D Molecular Viewer", timeout=5000)),
                ("Visualization", "/visualization/", lambda p: p.wait_for_selector("text=Data Visualization", timeout=5000)),
                ("API Health", "/api/health", lambda p: p.wait_for_selector("pre", timeout=5000)),
            ]

            for name, path, check in tests:
                start = time.time()
                try:
                    page.goto(f"{BASE_URL}{path}", wait_until="networkidle")
                    check(page)
                    results.append({"name": name, "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                    print(f"  [PASS] {name}")
                except Exception as e:
                    results.append({"name": name, "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                    print(f"  [FAIL] {name}: {str(e)[:60]}")

            # ================================================================
            # TEST GROUP 2: User Registration & Auth
            # ================================================================
            print("\n=== Authentication Tests ===")

            test_user = f"testuser_{int(time.time())}"
            test_email = f"{test_user}@test.com"

            start = time.time()
            try:
                page.goto(f"{BASE_URL}/auth/register", wait_until="networkidle")
                page.fill("input[name=email]", test_email)
                page.fill("input[name=username]", test_user)
                page.fill("input[name=password]", "testpass123")
                page.fill("input[name=confirm_password]", "testpass123")
                page.click("button[type=submit]")
                page.wait_for_timeout(1000)
                assert "Dashboard" in page.title() or "Molecular" in page.title()
                results.append({"name": "User Registration", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                print(f"  [PASS] User Registration")
            except Exception as e:
                results.append({"name": "User Registration", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] User Registration: {str(e)[:60]}")

            # Logout
            start = time.time()
            try:
                page.goto(f"{BASE_URL}/auth/logout", wait_until="networkidle")
                page.wait_for_timeout(500)
                results.append({"name": "User Logout", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                print(f"  [PASS] User Logout")
            except Exception as e:
                results.append({"name": "User Logout", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] User Logout: {str(e)[:60]}")

            # Login
            start = time.time()
            try:
                page.goto(f"{BASE_URL}/auth/login", wait_until="networkidle")
                page.fill("input[name=email]", test_email)
                page.fill("input[name=password]", "testpass123")
                page.click("button[type=submit]")
                page.wait_for_timeout(1000)
                results.append({"name": "User Login", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                print(f"  [PASS] User Login")
            except Exception as e:
                results.append({"name": "User Login", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] User Login: {str(e)[:60]}")

            # View Profile
            start = time.time()
            try:
                page.goto(f"{BASE_URL}/auth/profile", wait_until="networkidle")
                page.wait_for_selector(f"text={test_user}", timeout=5000)
                results.append({"name": "User Profile", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                print(f"  [PASS] User Profile")
            except Exception as e:
                results.append({"name": "User Profile", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] User Profile: {str(e)[:60]}")

            # ================================================================
            # TEST GROUP 3: Project CRUD
            # ================================================================
            print("\n=== Project CRUD Tests ===")
            project_name = f"E2E Test Project {int(time.time())}"

            start = time.time()
            try:
                page.goto(f"{BASE_URL}/projects/new", wait_until="networkidle")
                page.fill("input[name=name]", project_name)
                page.fill("textarea[name=description]", "Created by E2E test suite")
                page.click("button[type=submit]")
                page.wait_for_timeout(1000)
                assert project_name in page.content()
                results.append({"name": "Create Project", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                print(f"  [PASS] Create Project")
            except Exception as e:
                results.append({"name": "Create Project", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] Create Project: {str(e)[:60]}")

            # Get project ID from URL
            project_id = page.url.split("/")[-1] if "/" in page.url else ""

            start = time.time()
            try:
                page.goto(f"{BASE_URL}/projects/", wait_until="networkidle")
                assert project_name in page.content()
                results.append({"name": "List Projects", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                print(f"  [PASS] List Projects")
            except Exception as e:
                results.append({"name": "List Projects", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] List Projects: {str(e)[:60]}")

            # ================================================================
            # TEST GROUP 4: Settings
            # ================================================================
            print("\n=== Settings Tests ===")
            start = time.time()
            try:
                page.goto(f"{BASE_URL}/settings", wait_until="networkidle")
                page.fill("input[name=ai_model]", "deepseek-chat")
                page.click("button[type=submit]")
                page.wait_for_timeout(1000)
                assert "Settings saved" in page.content() or "saved" in page.content().lower()
                results.append({"name": "Save Settings", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                print(f"  [PASS] Save Settings")
            except Exception as e:
                results.append({"name": "Save Settings", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] Save Settings: {str(e)[:60]}")

            # ================================================================
            # TEST GROUP 5: Analysis Page
            # ================================================================
            print("\n=== Analysis Tests ===")
            start = time.time()
            try:
                if project_id:
                    page.goto(f"{BASE_URL}/projects/{project_id}/analysis/", wait_until="networkidle")
                    page.wait_for_timeout(500)
                    results.append({"name": "Analysis Page Loads", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                    print(f"  [PASS] Analysis Page Loads")
                else:
                    raise ValueError("No project ID")
            except Exception as e:
                results.append({"name": "Analysis Page Loads", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] Analysis Page Loads: {str(e)[:60]}")

            # ================================================================
            # TEST GROUP 6: Design Page
            # ================================================================
            print("\n=== Design Tests ===")
            start = time.time()
            try:
                if project_id:
                    page.goto(f"{BASE_URL}/projects/{project_id}/design/", wait_until="networkidle")
                    page.wait_for_timeout(500)
                    results.append({"name": "Design Page Loads", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                    print(f"  [PASS] Design Page Loads")
                else:
                    raise ValueError("No project ID")
            except Exception as e:
                results.append({"name": "Design Page Loads", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] Design Page Loads: {str(e)[:60]}")

            # ================================================================
            # TEST GROUP 7: Simulation Page
            # ================================================================
            print("\n=== Simulation Tests ===")
            start = time.time()
            try:
                if project_id:
                    page.goto(f"{BASE_URL}/projects/{project_id}/simulation/", wait_until="networkidle")
                    page.wait_for_timeout(500)
                    results.append({"name": "Simulation Page Loads", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                    print(f"  [PASS] Simulation Page Loads")
                else:
                    raise ValueError("No project ID")
            except Exception as e:
                results.append({"name": "Simulation Page Loads", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] Simulation Page Loads: {str(e)[:60]}")

            # ================================================================
            # TEST GROUP 8: Dark Mode Toggle
            # ================================================================
            print("\n=== UI Tests ===")
            start = time.time()
            try:
                page.goto(f"{BASE_URL}/", wait_until="networkidle")
                page.evaluate("localStorage.setItem('molecular-theme', 'dark')")
                page.reload()
                page.wait_for_timeout(500)
                is_dark = page.evaluate("document.documentElement.classList.contains('dark')")
                assert is_dark
                results.append({"name": "Dark Mode Persists", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                print(f"  [PASS] Dark Mode Persists")
            except Exception as e:
                results.append({"name": "Dark Mode Persists", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] Dark Mode Persists: {str(e)[:60]}")

            # ================================================================
            # TEST GROUP 9: 404 Error Page
            # ================================================================
            start = time.time()
            try:
                page.goto(f"{BASE_URL}/nonexistent-route-xyz", wait_until="networkidle")
                assert "404" in page.content() or "Not Found" in page.content() or "not found" in page.content().lower()
                results.append({"name": "404 Error Page", "status": "PASS", "duration": round(time.time() - start, 2), "error": ""})
                print(f"  [PASS] 404 Error Page")
            except Exception as e:
                results.append({"name": "404 Error Page", "status": "FAIL", "duration": round(time.time() - start, 2), "error": str(e)[:100]})
                print(f"  [FAIL] 404 Error Page: {str(e)[:60]}")

            browser.close()

    finally:
        monitor.stop()
        if flask_proc:
            flask_proc.terminate()
            flask_proc.wait(timeout=5)

    # ========================================================================
    # Generate Reports
    # ========================================================================
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = sum(1 for r in results if r["status"] == "FAIL")
    summary = monitor.get_summary()

    # Markdown Report
    md_lines = [
        f"# Molecular E2E Test Report",
        f"",
        f"**Date:** {TIMESTAMP}",
        f"**Total Tests:** {len(results)} | **Passed:** {passed} | **Failed:** {failed} | **Rate:** {round(passed/len(results)*100,1) if results else 0}%",
        f"",
        f"## System Resources",
        f"",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Duration | {summary.get('duration_sec', 0)}s |",
        f"| Samples | {summary.get('samples', 0)} |",
        f"| Avg CPU | {summary.get('cpu_avg', 0)}% |",
        f"| Max CPU | {summary.get('cpu_max', 0)}% |",
        f"| Avg RAM | {summary.get('ram_avg', 0)}% |",
        f"| Max RAM | {summary.get('ram_max', 0)}% |",
        f"| RAM Used | {summary.get('ram_used_gb', 0)} GB |",
        f"| GPU Available | {summary.get('gpu_available', False)} |",
        f"",
        f"## Test Results",
        f"",
        f"| # | Test | Status | Duration | Error |",
        f"|---|------|--------|----------|-------|",
    ]
    for i, r in enumerate(results, 1):
        md_lines.append(f"| {i} | {r['name']} | {'✅' if r['status'] == 'PASS' else '❌'} {r['status']} | {r.get('duration', 0)}s | {r.get('error', '')[:60]} |")

    md_lines.extend([
        f"",
        f"## Resource Graph",
        f"",
        f"![Resource Graph](result_test_case_{TIMESTAMP}.html)",
        f"",
        f"---",
        f"*Generated by Molecular E2E Test Suite*",
    ])
    MD_FILE.write_text("\n".join(md_lines), encoding="utf-8")

    # HTML Report
    html_content = generate_html_report(results, monitor)
    HTML_FILE.write_text(html_content, encoding="utf-8")

    print(f"\n{'='*60}")
    print(f"  Results: {passed}/{len(results)} passed ({failed} failed)")
    print(f"  Reports:")
    print(f"    {MD_FILE}")
    print(f"    {HTML_FILE}")
    print(f"{'='*60}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(run_tests())

