# ValoPulse C9 — Cloud9 VALORANT Tactical Scouting, Utility & Operator Profiler

Built for **Cloud9 x JetBrains: Sky's The Limit Hackathon 2026** (**Category 1: VALORANT / Game Changers** + Bonus **Best AI-Powered Workflow Story**).

- **Live Tactical War Room (GitHub Pages):** https://briantrivo.github.io/valopulse-c9/
- **Video Demo (1080p):** https://youtu.be/N6Lc1N9c0w8
- **GitHub Repository:** https://github.com/briantrivo/valopulse-c9
- **Category:** Category 1: VALORANT / Game Changers (Tactical Scouting, Utility Placement & Operator Profiler)
- **License:** MIT

## Features
1. **Zero-Auth Live VALORANT Catalog (`src/valorant_catalog.py`):** Queries `https://valorant-api.com/v1/agents?isPlayableCharacter=true` & `/v1/maps` (`30` playable agents, all `7` active VCT maps: `Ascent`, `Bind`, `Haven`, `Lotus`, `Sunset`, `Abyss`, `Pearl`) with deterministic offline fallback.
2. **Utility Placement & Coverage Gap Engine (`src/utility_engine.py`):** Evaluates Smoke, Recon, Flash, Molotov, and Sentinel lineups on normalized `(x, y)` coordinates per side (`Attack` / `Defense`) and flags missing tactical utility against any chosen comp.
3. **Operator (AWP) Economy & Counter Matrix (`src/operator_profiler.py`):** Evaluates the `4,700` credit glass-cannon threshold and `5,700+` full-armor threshold alongside agent mobility pools and historical OP kill counts to emit `LOW` / `MODERATE` / `ELEVATED` / `CRITICAL` threat profiles and lane-by-lane counter protocols.
4. **GRID Esports VALORANT Parser (`src/grid_val_adapter.py`):** Parses `seriesState` JSON into map Attack/Defense round splits, Pistol %, Eco conversion %, FK-FD differentials, and OP kill rankings.
5. **Dual-Mode Tactical UI (`web/index.html` & `docs/index.html`):** Works live against `src/server.py` (`http://127.0.0.1:8792`) or standalone zero-install static on GitHub Pages.

## Verification
- **Unit & API Integration Tests:** `python -m unittest discover -s tests -v` (`15/15` PASS)
- **Live Telemetry Probe:** `python scripts/probe_live.py` (`valorant-api.com` `30 agents, 7 maps`, `2,017`-byte Markdown dossier)
- **JetBrains PyCharm Static Inspection:** Headless `inspect.bat` (`PyCharm Community Edition 2025.2.6.1`, `INSPECT_EXIT=0`, zero flagged problems across `src/`). See [AI_SHOWCASE.md](AI_SHOWCASE.md).
