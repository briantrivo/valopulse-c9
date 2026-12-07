"""VALORANT Operator (AWP) economy threat profiler & Markdown coaching dossier exporter."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .utility_engine import MAP_OP_SIGHTLINES

OPERATOR_CREDIT_MIN = 4700
OPERATOR_HEAVY_SHIELD_MIN = 5700


def evaluate_operator_threat(
    map_name: str,
    enemy_credits: int,
    enemy_agents: list[str] | None = None,
    historical_op_kills: int = 0,
) -> dict[str, Any]:
    """Evaluate Operator buy likelihood (4700 bare / 5700+ full armor), risk tier, and counters."""
    credits = max(0, int(enemy_credits))
    pool = [str(a).strip() for a in (enemy_agents or ["Jett"]) if str(a).strip()]
    primary_awpers = {"jett", "chamber", "neon", "deadlock", "reyna"}
    has_awper_agent = any(a.lower() in primary_awpers for a in pool)

    if credits >= OPERATOR_HEAVY_SHIELD_MIN and (has_awper_agent or historical_op_kills >= 3):
        tier = "CRITICAL"
        likelihood_pct = 90
        buy_note = "Full Operator + Heavy Armor + Utility affordable."
    elif credits >= OPERATOR_CREDIT_MIN and (has_awper_agent or historical_op_kills >= 2):
        tier = "ELEVATED"
        likelihood_pct = 68
        buy_note = "Bare/Light-Shield Operator glass-cannon window active (>=4,700 cr)."
    elif credits >= OPERATOR_CREDIT_MIN:
        tier = "MODERATE"
        likelihood_pct = 42
        buy_note = "Credits >=4,700 available, though roster lacks a mobility/escape AWPer."
    else:
        tier = "LOW"
        likelihood_pct = 10
        buy_note = f"Below 4,700 credit floor (short by {OPERATOR_CREDIT_MIN - credits} credits)."

    sightlines = MAP_OP_SIGHTLINES.get(map_name, [])
    counters = [s["counter"] for s in sightlines] or [
        "Use early recon drone/prowler + double choke smoke before dry-peeking long lanes."
    ]
    return {
        "map": map_name,
        "enemy_credits": credits,
        "operator_threshold": OPERATOR_CREDIT_MIN,
        "full_armor_threshold": OPERATOR_HEAVY_SHIELD_MIN,
        "has_primary_awper": has_awper_agent,
        "historical_op_kills": int(historical_op_kills),
        "threat_tier": tier,
        "op_likelihood_pct": likelihood_pct,
        "economy_note": buy_note,
        "sightlines": sightlines,
        "counter_protocols": counters,
    }


def build_scouting_dossier_md(
    map_name: str,
    side: str,
    utility_report: dict[str, Any],
    op_report: dict[str, Any],
    series_summary: dict[str, Any] | None = None,
) -> str:
    """Render a clean Markdown coaching dossier for VCT stage & timeout prep."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# ValoPulse C9 — Pre-Match Tactical Dossier ({map_name} · {side})",
        f"*Generated: {ts} | Target Track: Cloud9 x JetBrains Category 1 (VALORANT)*",
        "",
        "## 1. Utility Placement & Coverage Audit",
        f"- **Utility Coverage Score:** `{utility_report['coverage_score_pct']}%`",
        f"- **Present Types:** {', '.join(utility_report['present_utility_types']) or 'None'}",
        f"- **Missing Utility Gaps:** {', '.join(utility_report['missing_utility_types']) or 'None (Balanced)'}",
        "- **Key Coaching Calls:**",
    ]
    for rec in utility_report.get("recommendations", []):
        lines.append(f"  - {rec}")
    lines.append("")
    lines.append("### Selected Utility Lineups")
    for node in utility_report.get("nodes", [])[:6]:
        lines.append(
            f"- **{node['kind']} ({node['agent']})** @ `{node['callout']}` `({node['x']}, {node['y']})` — {node['purpose']}"
        )

    lines.extend(
        [
            "",
            "## 2. Operator (AWP) Economy & Threat Profile",
            f"- **Threat Tier:** `{op_report['threat_tier']}` (`{op_report['op_likelihood_pct']}%` likelihood @ `{op_report['enemy_credits']}` credits)",
            f"- **Economy Assessment:** {op_report['economy_note']}",
            "- **Anti-Operator Counter Protocols:**",
        ]
    )
    for c in op_report.get("counter_protocols", []):
        lines.append(f"  - {c}")

    if series_summary and series_summary.get("players"):
        lines.extend(["", "## 3. GRID Series Opponent Telemetry"])
        for m in series_summary.get("maps", []):
            t_str = " vs ".join(
                f"{t['name']} ({t['score']} | ATK {t['attack_win_pct']}% / DEF {t['defense_win_pct']}% / Pistol {t['pistol_win_pct']}%)"
                for t in m.get("teams", [])
            )
            lines.append(f"- **Game {m['game_number']} — {m['map']}:** {t_str}")
        lines.append("")
        lines.append("| Player | Team | Agent | K/D | FK-FD Diff | OP Kills |")
        lines.append("| :--- | :--- | :--- | :-: | :-: | :-: |")
        for p in series_summary["players"][:6]:
            lines.append(
                f"| {p['name']} | {p['team']} | {p['agent']} | {p['kd']} | {p['fk_diff']:+d} | {p['op_kills']} |"
            )

    return "\n".join(lines) + "\n"
