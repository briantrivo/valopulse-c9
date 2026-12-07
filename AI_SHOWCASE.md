# AI-Powered Workflow Story — Building ValoPulse C9 with JetBrains PyCharm & Multi-Agent Engineering

**Bonus Category Submission (`Best AI-Powered Workflow Story` — Cloud9 x JetBrains: Sky's The Limit Hackathon 2026)**

---

## 1. The VCT Coaching Bottleneck
VALORANT coaching staffs preparing between Bo3 maps or inside a 60-second tactical timeout need immediate answers to three questions:
1. Does our opponent's credit state (`>= 4,700` or `>= 5,700` cr) unlock an Operator (`AWP`) angle on key lanes like Ascent Mid Link or Haven C Long?
2. Which Smoke, Recon, Flash, or Sentinel utility gaps appear if we swap agents in a map's Attack vs Defense setup?
3. What do GRID Esports `seriesState` metrics (Attack/Defense splits, Pistol win %, FK-FD differential, OP kills) tell our IGL in plain Markdown?

## 2. Clean Domain Architecture & JetBrains PyCharm Verification
Using structured AI orchestration, **ValoPulse C9** was cleanly partitioned into four zero-dependency Python modules (`src/valorant_catalog.py`, `src/grid_val_adapter.py`, `src/utility_engine.py`, `src/operator_profiler.py`) plus a stdlib `ThreadingHTTPServer` (`src/server.py`).

### Headless Inspection with JetBrains PyCharm Community Edition (`2025.2.6.1`)
Every file in `src/` was inspected locally using **PyCharm Community Edition `2025.2.6.1` (`build PC-252.28539.58`)**:

```powershell
& "C:\Program Files\JetBrains\PyCharm Community Edition 2025.2.6.1\bin\inspect.bat" `
  "d:\AGENT OHANA\valopulse-c9" `
  "d:\AGENT OHANA\valopulse-c9\inspection_report" `
  -e -d "d:\AGENT OHANA\valopulse-c9\src" -v2
```

PyCharm completed inspection across all 6 source modules (`src/__init__.py`, `src/valorant_catalog.py`, `src/grid_val_adapter.py`, `src/utility_engine.py`, `src/operator_profiler.py`, `src/server.py`) with **`INSPECT_EXIT=0`**, verifying clean type annotations, immutable dataclasses, and error-handling paths.

## 3. End-to-End Automated Proof
- **`15/15` Unit & HTTP Loopback Tests (`python -m unittest discover -s tests -v`):** Validates offline fallback catalogs, malformed GRID payload guards, all 7 VCT maps (`Ascent`, `Bind`, `Haven`, `Lotus`, `Sunset`, `Abyss`, `Pearl`), Attack & Defense gap detection, `4,700 / 5,700` credit thresholds, Markdown export, and all HTTP API endpoints.
- **Live Zero-Auth API Probe (`scripts/probe_live.py`):** Verified live fetch of `30` playable agents and `7` VCT maps from `valorant-api.com`.
- **Standalone + Local War Room UI (`docs/index.html` & `web/index.html`):** Interactive SVG tactical minimap with Operator sightline alerts and 1-click `.md` coaching dossier export.
