"""GRID Esports VALORANT seriesState JSON parser & VCT scouting dataset."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PlayerImpact:
    """Normalized VALORANT player round impact metrics extracted from GRID data."""

    name: str
    team: str
    agent: str
    kills: int
    deaths: int
    first_bloods: int
    first_deaths: int
    op_kills: int

    def to_dict(self) -> dict[str, Any]:
        kd = round(self.kills / max(1, self.deaths), 2)
        fk_diff = self.first_bloods - self.first_deaths
        return {
            "name": self.name,
            "team": self.team,
            "agent": self.agent,
            "kills": self.kills,
            "deaths": self.deaths,
            "kd": kd,
            "first_bloods": self.first_bloods,
            "first_deaths": self.first_deaths,
            "fk_diff": fk_diff,
            "op_kills": self.op_kills,
        }


SAMPLE_SERIES_PRESETS: dict[str, dict[str, Any]] = {
    "vct-c9-sen-ascent": {
        "seriesState": {
            "id": "grid-val-2026-c9-sen",
            "title": {"name": "valorant"},
            "teams": [{"name": "Cloud9"}, {"name": "Sentinels"}],
            "games": [
                {
                    "sequenceNumber": 1,
                    "map": {"name": "Ascent"},
                    "teams": [
                        {
                            "name": "Cloud9",
                            "score": 13,
                            "attackWins": 6,
                            "attackRounds": 10,
                            "defenseWins": 7,
                            "defenseRounds": 12,
                            "pistolWins": 2,
                            "pistolRounds": 2,
                            "ecoConversionPct": 33.3,
                            "players": [
                                {"name": "OXY", "character": {"name": "Jett"}, "kills": 24, "deaths": 14, "firstKills": 6, "firstDeaths": 2, "operatorKills": 7},
                                {"name": "v1c", "character": {"name": "Omen"}, "kills": 17, "deaths": 13, "firstKills": 2, "firstDeaths": 1, "operatorKills": 0},
                                {"name": "Xeppaa", "character": {"name": "Kayo"}, "kills": 16, "deaths": 15, "firstKills": 3, "firstDeaths": 3, "operatorKills": 0},
                                {"name": "moose", "character": {"name": "Cypher"}, "kills": 14, "deaths": 12, "firstKills": 1, "firstDeaths": 2, "operatorKills": 0},
                                {"name": "rossy", "character": {"name": "Sova"}, "kills": 18, "deaths": 13, "firstKills": 3, "firstDeaths": 1, "operatorKills": 0},
                            ],
                        },
                        {
                            "name": "Sentinels",
                            "score": 9,
                            "attackWins": 5,
                            "attackRounds": 12,
                            "defenseWins": 4,
                            "defenseRounds": 10,
                            "pistolWins": 0,
                            "pistolRounds": 2,
                            "ecoConversionPct": 20.0,
                            "players": [
                                {"name": "zekken", "character": {"name": "Jett"}, "kills": 19, "deaths": 18, "firstKills": 4, "firstDeaths": 5, "operatorKills": 5},
                                {"name": "N4RRATE", "character": {"name": "Sova"}, "kills": 15, "deaths": 17, "firstKills": 2, "firstDeaths": 3, "operatorKills": 0},
                                {"name": "bang", "character": {"name": "Omen"}, "kills": 12, "deaths": 18, "firstKills": 1, "firstDeaths": 2, "operatorKills": 0},
                                {"name": "johnqt", "character": {"name": "Cypher"}, "kills": 13, "deaths": 17, "firstKills": 1, "firstDeaths": 2, "operatorKills": 0},
                                {"name": "Zellsis", "character": {"name": "Kayo"}, "kills": 11, "deaths": 19, "firstKills": 1, "firstDeaths": 3, "operatorKills": 0},
                            ],
                        },
                    ],
                },
                {
                    "sequenceNumber": 2,
                    "map": {"name": "Haven"},
                    "teams": [
                        {
                            "name": "Cloud9",
                            "score": 13,
                            "attackWins": 7,
                            "attackRounds": 12,
                            "defenseWins": 6,
                            "defenseRounds": 11,
                            "pistolWins": 1,
                            "pistolRounds": 2,
                            "ecoConversionPct": 25.0,
                            "players": [
                                {"name": "OXY", "character": {"name": "Neon"}, "kills": 22, "deaths": 16, "firstKills": 5, "firstDeaths": 3, "operatorKills": 4},
                                {"name": "v1c", "character": {"name": "Omen"}, "kills": 16, "deaths": 14, "firstKills": 2, "firstDeaths": 2, "operatorKills": 0},
                                {"name": "Xeppaa", "character": {"name": "Breach"}, "kills": 15, "deaths": 15, "firstKills": 2, "firstDeaths": 2, "operatorKills": 0},
                                {"name": "moose", "character": {"name": "Cypher"}, "kills": 17, "deaths": 13, "firstKills": 2, "firstDeaths": 1, "operatorKills": 0},
                                {"name": "rossy", "character": {"name": "Sova"}, "kills": 16, "deaths": 14, "firstKills": 3, "firstDeaths": 2, "operatorKills": 0},
                            ],
                        },
                        {
                            "name": "Sentinels",
                            "score": 10,
                            "attackWins": 5,
                            "attackRounds": 11,
                            "defenseWins": 5,
                            "defenseRounds": 12,
                            "pistolWins": 1,
                            "pistolRounds": 2,
                            "ecoConversionPct": 18.2,
                            "players": [
                                {"name": "zekken", "character": {"name": "Raze"}, "kills": 20, "deaths": 18, "firstKills": 4, "firstDeaths": 4, "operatorKills": 1},
                                {"name": "N4RRATE", "character": {"name": "Sova"}, "kills": 15, "deaths": 17, "firstKills": 2, "firstDeaths": 3, "operatorKills": 0},
                                {"name": "bang", "character": {"name": "Omen"}, "kills": 13, "deaths": 17, "firstKills": 1, "firstDeaths": 2, "operatorKills": 0},
                                {"name": "johnqt", "character": {"name": "Vyse"}, "kills": 12, "deaths": 17, "firstKills": 1, "firstDeaths": 2, "operatorKills": 0},
                                {"name": "Zellsis", "character": {"name": "Breach"}, "kills": 12, "deaths": 17, "firstKills": 2, "firstDeaths": 3, "operatorKills": 0},
                            ],
                        },
                    ],
                },
            ],
        }
    }
}


def parse_grid_valorant_series(payload: dict[str, Any]) -> dict[str, Any]:
    """Parse GRID seriesState VALORANT JSON into map splits, pistol/eco rates, and player OP/FK impact."""
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a JSON object.")
    root = payload.get("seriesState") if isinstance(payload.get("seriesState"), dict) else payload
    games = root.get("games")
    if not isinstance(games, list) or not games:
        raise ValueError("GRID seriesState payload must include a non-empty 'games' list.")

    map_summaries: list[dict[str, Any]] = []
    players: list[PlayerImpact] = []

    for idx, g in enumerate(games, 1):
        if not isinstance(g, dict):
            raise ValueError(f"Game entry #{idx} must be an object.")
        map_name = str(((g.get("map") or {}).get("name")) or f"Map-{idx}")
        teams = g.get("teams") or []
        if not isinstance(teams, list) or len(teams) < 2:
            raise ValueError(f"Game {idx} ({map_name}) must contain 2 teams.")

        team_stats = []
        for t in teams:
            tname = str(t.get("name") or "Unknown")
            atk_w = int(t.get("attackWins") or 0)
            atk_r = max(1, int(t.get("attackRounds") or 1))
            def_w = int(t.get("defenseWins") or 0)
            def_r = max(1, int(t.get("defenseRounds") or 1))
            pis_w = int(t.get("pistolWins") or 0)
            pis_r = max(1, int(t.get("pistolRounds") or 2))
            team_stats.append(
                {
                    "name": tname,
                    "score": int(t.get("score") or (atk_w + def_w)),
                    "attack_win_pct": round((atk_w / atk_r) * 100.0, 1),
                    "defense_win_pct": round((def_w / def_r) * 100.0, 1),
                    "pistol_win_pct": round((pis_w / pis_r) * 100.0, 1),
                    "eco_conversion_pct": round(float(t.get("ecoConversionPct") or 0.0), 1),
                }
            )
            for p in t.get("players") or []:
                char_name = str(((p.get("character") or {}).get("name")) or "Flex")
                players.append(
                    PlayerImpact(
                        name=str(p.get("name") or "Player"),
                        team=tname,
                        agent=char_name,
                        kills=int(p.get("kills") or 0),
                        deaths=int(p.get("deaths") or 0),
                        first_bloods=int(p.get("firstKills") or p.get("firstBloods") or 0),
                        first_deaths=int(p.get("firstDeaths") or 0),
                        op_kills=int(p.get("operatorKills") or 0),
                    )
                )

        map_summaries.append(
            {
                "game_number": int(g.get("sequenceNumber") or idx),
                "map": map_name,
                "teams": team_stats,
            }
        )

    player_dicts = sorted([p.to_dict() for p in players], key=lambda x: (x["fk_diff"], x["kd"]), reverse=True)
    op_threats = [p for p in player_dicts if p["op_kills"] >= 3]
    return {
        "series_id": str(root.get("id") or "custom-grid-series"),
        "game_count": len(map_summaries),
        "maps": map_summaries,
        "players": player_dicts,
        "top_op_threats": op_threats,
    }
