"""Zero-auth live VALORANT catalog client (valorant-api.com) with offline VCT fallback."""

from __future__ import annotations

import json
import ssl
import time
import urllib.request
from typing import Any

AGENTS_URL = "https://valorant-api.com/v1/agents?isPlayableCharacter=true"
MAPS_URL = "https://valorant-api.com/v1/maps"

ACTIVE_VCT_MAPS: list[dict[str, Any]] = [
    {"name": "Ascent", "uuid": "7eaecc1b-4337-bbf6-6ab9-04b8f06b3319", "sites": ["A", "B"], "op_friendly": True},
    {"name": "Bind", "uuid": "2c9d57ec-4431-9c5e-2939-8f9ef6dd5cba", "sites": ["A", "B"], "op_friendly": False},
    {"name": "Haven", "uuid": "2bee0dc9-4ffe-519b-1cbd-7fbe763a6047", "sites": ["A", "B", "C"], "op_friendly": True},
    {"name": "Lotus", "uuid": "2fe4ed3a-450a-948b-6d6b-e89a78e680a9", "sites": ["A", "B", "C"], "op_friendly": True},
    {"name": "Sunset", "uuid": "92584fbe-486a-b1b2-9faa-39b0f486b498", "sites": ["A", "B"], "op_friendly": False},
    {"name": "Abyss", "uuid": "224b0a95-48b9-f703-1bd8-67aca101a61f", "sites": ["A", "B"], "op_friendly": True},
    {"name": "Pearl", "uuid": "fd267378-4d1d-484f-ff52-77821ed10dc2", "sites": ["A", "B"], "op_friendly": True},
]

FALLBACK_AGENTS: list[dict[str, str]] = [
    {"name": "Jett", "role": "Duelist", "uuid": "add6443a-41bd-e414-f6ad-e58d267f4e95"},
    {"name": "Raze", "role": "Duelist", "uuid": "f94c3b30-42be-e959-889c-5aa313dba261"},
    {"name": "Neon", "role": "Duelist", "uuid": "bb2a4828-46eb-8cd1-e765-15848195d751"},
    {"name": "Omen", "role": "Controller", "uuid": "8e253930-4c05-31dd-1b6c-968525494517"},
    {"name": "Brimstone", "role": "Controller", "uuid": "9f0d8ba9-4140-b941-57d3-a7ad57c6b417"},
    {"name": "Viper", "role": "Controller", "uuid": "707eab51-4836-f488-046a-cda6bf494859"},
    {"name": "Astra", "role": "Controller", "uuid": "41fb69c1-4189-7b37-f117-bcaf1e96f1bf"},
    {"name": "Sova", "role": "Initiator", "uuid": "320b2a48-4d9b-a075-30f1-1f93a9b638fa"},
    {"name": "Fade", "role": "Initiator", "uuid": "dade69b4-4f5a-8528-247b-219e5a1facd6"},
    {"name": "Breach", "role": "Initiator", "uuid": "5f8d3a7f-467b-97f3-062c-13acf203c006"},
    {"name": "Kayo", "role": "Initiator", "uuid": "601dbbe7-43ce-be57-2a40-4abd24953621"},
    {"name": "Cypher", "role": "Sentinel", "uuid": "117ed9e3-49f3-6512-3ccf-0cada7e3823b"},
    {"name": "Killjoy", "role": "Sentinel", "uuid": "1e58de9c-4950-5125-93e9-a0aee9f98746"},
    {"name": "Vyse", "role": "Sentinel", "uuid": "efba5359-4016-a2e5-7626-b1ae76a95940"},
]


def _ssl_context() -> ssl.SSLContext:
    try:
        import certifi  # type: ignore

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def _fetch_json(url: str, timeout: float = 8.0) -> dict[str, Any]:
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler({}),
        urllib.request.HTTPSHandler(context=_ssl_context()),
    )
    req = urllib.request.Request(url, headers={"User-Agent": "ValoPulse-C9/1.0"})
    with opener.open(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_catalog(allow_live: bool = True, timeout: float = 6.0) -> dict[str, Any]:
    """Load playable VALORANT agents and VCT maps cleanly with deterministic offline fallback."""
    t0 = time.perf_counter()
    if allow_live:
        try:
            agents_raw = _fetch_json(AGENTS_URL, timeout=timeout).get("data", [])
            maps_raw = _fetch_json(MAPS_URL, timeout=timeout).get("data", [])
            agents = [
                {
                    "name": str(a.get("displayName", "")),
                    "role": str((a.get("role") or {}).get("displayName", "Flex")),
                    "uuid": str(a.get("uuid", "")),
                }
                for a in agents_raw
                if a.get("displayName")
            ]
            active_names = {m["name"].lower() for m in ACTIVE_VCT_MAPS}
            live_by_name = {
                str(m.get("displayName", "")).lower(): m for m in maps_raw if m.get("displayName")
            }
            vct_maps = []
            for base in ACTIVE_VCT_MAPS:
                live_m = live_by_name.get(base["name"].lower(), {})
                callouts = live_m.get("callouts") or []
                vct_maps.append(
                    {
                        "name": base["name"],
                        "uuid": str(live_m.get("uuid") or base["uuid"]),
                        "sites": base["sites"],
                        "op_friendly": base["op_friendly"],
                        "callout_count": len(callouts),
                    }
                )
            if agents:
                return {
                    "source": "valorant-api.com",
                    "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                    "agent_count": len(agents),
                    "map_count": len(vct_maps),
                    "total_api_maps": len(active_names & set(live_by_name.keys())),
                    "agents": agents,
                    "maps": vct_maps,
                }
        except Exception:
            pass

    return {
        "source": "offline-fallback",
        "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "agent_count": len(FALLBACK_AGENTS),
        "map_count": len(ACTIVE_VCT_MAPS),
        "total_api_maps": len(ACTIVE_VCT_MAPS),
        "agents": list(FALLBACK_AGENTS),
        "maps": [dict(m, callout_count=12) for m in ACTIVE_VCT_MAPS],
    }
