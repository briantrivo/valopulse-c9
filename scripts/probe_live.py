"""Zero-auth live telemetry & VALORANT scouting dossier verification script."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.grid_val_adapter import SAMPLE_SERIES_PRESETS, parse_grid_valorant_series  # noqa: E402
from src.operator_profiler import build_scouting_dossier_md, evaluate_operator_threat  # noqa: E402
from src.utility_engine import analyze_utility_plan  # noqa: E402
from src.valorant_catalog import load_catalog  # noqa: E402


def main() -> None:
    cat = load_catalog(allow_live=True, timeout=8.0)
    print(f"CATALOG source={cat['source']} agents={cat['agent_count']} maps={cat['map_count']} latency={cat['latency_ms']}ms")

    series = parse_grid_valorant_series(SAMPLE_SERIES_PRESETS["vct-c9-sen-ascent"])
    util = analyze_utility_plan("Ascent", "Attack", ["Jett", "Omen", "Sova", "Kayo", "Cypher"])
    op = evaluate_operator_threat("Ascent", 5900, ["Jett", "Omen", "Sova"], historical_op_kills=5)
    md = build_scouting_dossier_md("Ascent", "Attack", util, op, series)
    print(json.dumps({
        "series_id": series["series_id"],
        "games": series["game_count"],
        "top_op_threats": series["top_op_threats"],
        "coverage_pct": util["coverage_score_pct"],
        "op_tier": op["threat_tier"],
        "dossier_bytes": len(md.encode("utf-8")),
    }, indent=2))


if __name__ == "__main__":
    main()
