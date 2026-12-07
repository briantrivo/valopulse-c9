"""Tactical utility placement, choke coverage, and execute-plan engine for VALORANT VCT maps."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class UtilityNode:
    """Single tactical utility callout on normalized (0-100, 0-100) minimap coordinates."""

    id: str
    map_name: str
    site: str
    side: str
    kind: str  # Smoke | Recon | Flash | Molotov | Sentinel
    agent: str
    callout: str
    x: int
    y: int
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "map_name": self.map_name,
            "site": self.site,
            "side": self.side,
            "kind": self.kind,
            "agent": self.agent,
            "callout": self.callout,
            "x": self.x,
            "y": self.y,
            "purpose": self.purpose,
        }


UTILITY_PLAYBOOK: dict[str, list[UtilityNode]] = {
    "Ascent": [
        UtilityNode("ASC-A-SMK1", "Ascent", "A", "Attack", "Smoke", "Omen", "A Heaven", 28, 26, "Denies A Heaven AWPer & Tree crossfire"),
        UtilityNode("ASC-A-SMK2", "Ascent", "A", "Attack", "Smoke", "Omen", "A Door / Tree", 42, 34, "Isolates Switch vs Catwalk split timing"),
        UtilityNode("ASC-A-REC1", "Ascent", "A", "Attack", "Recon", "Sova", "A Dice Backwall", 25, 38, "Reveals Hell, Dice, and Generator anchor positions"),
        UtilityNode("ASC-A-FLS1", "Ascent", "A", "Attack", "Flash", "Kayo", "A Main Pop High", 22, 54, "Blinds Wine/Hell peeks on entry"),
        UtilityNode("ASC-A-MOL1", "Ascent", "A", "Attack", "Molotov", "Kayo", "A Generator Default", 26, 44, "Forces retake defuser off default cover"),
        UtilityNode("ASC-A-SEN1", "Ascent", "A", "Defense", "Sentinel", "Cypher", "A Main One-Way & Trip", 23, 56, "Halts fast A crunch & catches Jett updraft"),
        UtilityNode("ASC-B-SMK1", "Ascent", "B", "Attack", "Smoke", "Omen", "B Market & CT Spawn", 64, 30, "Cuts Market/CT double-swing during B lane hit"),
        UtilityNode("ASC-B-REC1", "Ascent", "B", "Attack", "Recon", "Sova", "B Shed Pillar", 78, 36, "Clears Logs, Lane, and Back Site simultaneously"),
        UtilityNode("ASC-B-MOL1", "Ascent", "B", "Defense", "Molotov", "Killjoy", "B Main Lane Choke", 72, 62, "Stalls 5-man B rush before Market rotate"),
    ],
    "Bind": [
        UtilityNode("BND-A-SMK1", "Bind", "A", "Attack", "Smoke", "Brimstone", "A Heaven & Triple", 34, 24, "Seals Lamps/Heaven off U-Hall take"),
        UtilityNode("BND-A-REC1", "Bind", "A", "Attack", "Recon", "Fade", "A Truck Roof", 26, 38, "Reveals U-Hall & Bench anchors"),
        UtilityNode("BND-A-FLS1", "Bind", "A", "Attack", "Flash", "Breach", "A Showers Breach Wall", 18, 42, "Stuns/flashes Showers hold"),
        UtilityNode("BND-B-SMK1", "Bind", "B", "Attack", "Smoke", "Brimstone", "B Elbow & CT", 72, 22, "Protects Hookah drop & Long plant"),
        UtilityNode("BND-B-SEN1", "Bind", "B", "Defense", "Sentinel", "Cypher", "B Hookah Drop + Long", 68, 52, "Alerts B split early"),
    ],
    "Haven": [
        UtilityNode("HAV-A-SMK1", "Haven", "A", "Attack", "Smoke", "Omen", "A Heaven & CT", 22, 24, "Blocks A Heaven OP angle from A Long"),
        UtilityNode("HAV-A-REC1", "Haven", "A", "Attack", "Recon", "Sova", "A Backwall High", 24, 34, "Sweeps Hell & Back Site before entry"),
        UtilityNode("HAV-B-FLS1", "Haven", "B", "Defense", "Flash", "Breach", "Mid Window Flash", 50, 48, "Supports Mid aggressive pick"),
        UtilityNode("HAV-C-SMK1", "Haven", "C", "Attack", "Smoke", "Omen", "Garage & CT", 76, 30, "Cuts C Long OP rotation"),
        UtilityNode("HAV-C-SEN1", "Haven", "C", "Defense", "Sentinel", "Cypher", "C Long & Garage Trip", 78, 58, "Locks down C Solo anchor"),
    ],
    "Lotus": [
        UtilityNode("LOT-A-FLS1", "Lotus", "A", "Attack", "Flash", "Breach", "A Rubble Fault Line", 22, 48, "Wins early A Main orb control"),
        UtilityNode("LOT-A-SMK1", "Lotus", "A", "Attack", "Smoke", "Omen", "A Stairs & Drop", 26, 28, "Seals Tree/Heaven on A hit"),
        UtilityNode("LOT-C-REC1", "Lotus", "C", "Attack", "Recon", "Fade", "C Waterfall Roof", 78, 36, "Reveals Bend & Waterfall"),
        UtilityNode("LOT-C-SEN1", "Lotus", "C", "Defense", "Sentinel", "Killjoy", "C Mound Lockdown", 75, 52, "Anchors rotating Door retake"),
    ],
    "Sunset": [
        UtilityNode("SUN-A-SMK1", "Sunset", "A", "Attack", "Smoke", "Omen", "A Alley & CT", 26, 26, "Isolates Elbow fight safely"),
        UtilityNode("SUN-B-REC1", "Sunset", "B", "Attack", "Recon", "Sova", "B Pillar High", 76, 34, "Checks Market & Pillar hold"),
        UtilityNode("SUN-B-SEN1", "Sunset", "B", "Defense", "Sentinel", "Cypher", "B Main Unbreakable Trip", 74, 58, "Punishes B Main burst entry"),
    ],
    "Abyss": [
        UtilityNode("ABY-A-SMK1", "Abyss", "A", "Attack", "Smoke", "Astra", "A Bridge & Secret", 24, 28, "Prevents deep A Main OP peek"),
        UtilityNode("ABY-B-REC1", "Abyss", "B", "Attack", "Recon", "Sova", "B Danger Tower", 76, 36, "Scans Heaven/Tower elevation"),
        UtilityNode("ABY-B-MOL1", "Abyss", "B", "Attack", "Molotov", "Viper", "B Default Edge", 72, 46, "Delays defuse behind pillar"),
    ],
    "Pearl": [
        UtilityNode("PRL-A-SMK1", "Pearl", "A", "Attack", "Smoke", "Astra", "A Dugout & Flowers", 26, 26, "Blocks Art/CT split angles"),
        UtilityNode("PRL-B-REC1", "Pearl", "B", "Attack", "Recon", "Fade", "B Ramp Hall", 76, 40, "Tags B Long ramp AWPer"),
        UtilityNode("PRL-B-MOL1", "Pearl", "B", "Attack", "Molotov", "Viper", "B Default Plant", 74, 48, "Enforces post-plant spam from B Long"),
    ],
}

MAP_OP_SIGHTLINES: dict[str, list[dict[str, Any]]] = {
    "Ascent": [
        {"lane": "Mid Link -> Mid Top", "side": "Defense", "x1": 52, "y1": 34, "x2": 50, "y2": 64, "counter": "Mid Catwalk smoke + Kayo/Sova knife on Tiles"},
        {"lane": "A Heaven -> A Main", "side": "Defense", "x1": 28, "y1": 24, "x2": 22, "y2": 58, "counter": "Double-smoke Heaven/Door + high pop-flash"},
    ],
    "Bind": [
        {"lane": "B Long -> Garden", "side": "Defense", "x1": 74, "y1": 30, "x2": 76, "y2": 70, "counter": "Fade Haunt over B Long wall + Hookah split"},
    ],
    "Haven": [
        {"lane": "C Long -> Cubby", "side": "Defense", "x1": 78, "y1": 30, "x2": 78, "y2": 72, "counter": "Omen nearsight + Sova drone down C Long"},
        {"lane": "A Long -> Garden", "side": "Defense", "x1": 22, "y1": 28, "x2": 20, "y2": 68, "counter": "Breach Fault Line / A Short double-up"},
    ],
    "Lotus": [
        {"lane": "C Mound Cross", "side": "Defense", "x1": 78, "y1": 32, "x2": 76, "y2": 66, "counter": "Fade Eye on Waterfall + Raze satchels"},
    ],
    "Sunset": [
        {"lane": "Mid Top -> Courtyard", "side": "Defense", "x1": 50, "y1": 32, "x2": 50, "y2": 66, "counter": "Early Mid Top smoke or Breach stun"},
    ],
    "Abyss": [
        {"lane": "B Long Danger", "side": "Defense", "x1": 76, "y1": 28, "x2": 76, "y2": 70, "counter": "Astra smoke Danger + Sova Recon Tower"},
    ],
    "Pearl": [
        {"lane": "B Long Ramp", "side": "Defense", "x1": 76, "y1": 28, "x2": 76, "y2": 74, "counter": "Astra Pull on Screen + Fade Prowler down Ramp"},
    ],
}


def analyze_utility_plan(
    map_name: str,
    side: str = "Attack",
    agents: list[str] | None = None,
) -> dict[str, Any]:
    """Compute tactical utility lineups, role coverage score, and missing utility gaps."""
    clean_map = next((k for k in UTILITY_PLAYBOOK if k.lower() == str(map_name or "").strip().lower()), None)
    if not clean_map:
        raise ValueError(f"Unsupported VCT map '{map_name}'. Allowed: {', '.join(UTILITY_PLAYBOOK.keys())}")
    clean_side = "Defense" if str(side or "").strip().lower() == "defense" else "Attack"
    roster = {str(a).strip().lower() for a in (agents or []) if str(a).strip()}

    all_nodes = UTILITY_PLAYBOOK[clean_map]
    side_nodes = [n for n in all_nodes if n.side == clean_side] or all_nodes
    matched = [n for n in side_nodes if not roster or n.agent.lower() in roster]

    present_kinds = {n.kind for n in matched}
    essential_kinds = {"Smoke", "Recon", "Flash"} if clean_side == "Attack" else {"Sentinel", "Smoke"}
    missing_kinds = sorted(essential_kinds - present_kinds)
    coverage_score = round((len(essential_kinds & present_kinds) / len(essential_kinds)) * 100.0, 1)

    recs = []
    if "Smoke" in missing_kinds:
        recs.append(f"Add a Controller (Omen/Astra/Brimstone) for {clean_map} {clean_side} choke isolation.")
    if "Recon" in missing_kinds:
        recs.append("Add Sova or Fade Recon to clear deep off-angles & Operator holds.")
    if "Flash" in missing_kinds:
        recs.append("Add Kayo or Breach pop-flash utility for entry duels.")
    if "Sentinel" in missing_kinds:
        recs.append("Add Cypher or Killjoy anchor utility to stall fast multi-man executes.")
    if not recs:
        recs.append(f"Balanced tactical utility kit ready on {clean_map} ({clean_side}). Prioritize trade spacing.")

    return {
        "map": clean_map,
        "side": clean_side,
        "agents_input": sorted(roster),
        "coverage_score_pct": coverage_score,
        "present_utility_types": sorted(present_kinds),
        "missing_utility_types": missing_kinds,
        "nodes": [n.to_dict() for n in side_nodes],
        "matched_nodes": [n.to_dict() for n in matched],
        "op_sightlines": MAP_OP_SIGHTLINES.get(clean_map, []),
        "recommendations": recs,
    }
