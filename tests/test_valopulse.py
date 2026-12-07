"""Comprehensive unittest suite for ValoPulse C9 (Cloud9 x JetBrains Cat 1 VALORANT)."""

from __future__ import annotations

import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.grid_val_adapter import SAMPLE_SERIES_PRESETS, parse_grid_valorant_series  # noqa: E402
from src.operator_profiler import (  # noqa: E402
    OPERATOR_CREDIT_MIN,
    OPERATOR_HEAVY_SHIELD_MIN,
    build_scouting_dossier_md,
    evaluate_operator_threat,
)
from src.server import ValoPulseHandler, create_server  # noqa: E402
from src.utility_engine import UTILITY_PLAYBOOK, analyze_utility_plan  # noqa: E402
from src.valorant_catalog import ACTIVE_VCT_MAPS, FALLBACK_AGENTS, load_catalog  # noqa: E402


class TestValoPulseC9(unittest.TestCase):
    def test_01_catalog_offline_fallback_schema(self):
        cat = load_catalog(allow_live=False)
        self.assertEqual(cat["source"], "offline-fallback")
        self.assertEqual(cat["agent_count"], len(FALLBACK_AGENTS))
        self.assertEqual(cat["map_count"], len(ACTIVE_VCT_MAPS))
        names = {m["name"] for m in cat["maps"]}
        self.assertIn("Ascent", names)
        self.assertIn("Lotus", names)

    def test_02_grid_series_parser_valid(self):
        res = parse_grid_valorant_series(SAMPLE_SERIES_PRESETS["vct-c9-sen-ascent"])
        self.assertEqual(res["series_id"], "grid-val-2026-c9-sen")
        self.assertEqual(res["game_count"], 2)
        self.assertEqual(res["maps"][0]["map"], "Ascent")
        self.assertGreaterEqual(len(res["top_op_threats"]), 2)
        names = [p["name"] for p in res["players"]]
        self.assertIn("OXY", names)
        self.assertIn("zekken", names)

    def test_03_grid_series_parser_rejects_bad_payloads(self):
        with self.assertRaises(ValueError):
            parse_grid_valorant_series([])  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            parse_grid_valorant_series({"seriesState": {"games": []}})
        with self.assertRaises(ValueError):
            parse_grid_valorant_series({"games": [{"map": {"name": "Ascent"}, "teams": [{"name": "OnlyOne"}]}]})

    def test_04_utility_engine_full_coverage_ascent(self):
        res = analyze_utility_plan("Ascent", "Attack", ["Jett", "Omen", "Sova", "Kayo", "Cypher"])
        self.assertEqual(res["map"], "Ascent")
        self.assertEqual(res["side"], "Attack")
        self.assertEqual(res["coverage_score_pct"], 100.0)
        self.assertEqual(res["missing_utility_types"], [])
        self.assertGreaterEqual(len(res["nodes"]), 5)

    def test_05_utility_engine_detects_missing_smoke_and_recon(self):
        res = analyze_utility_plan("Ascent", "Attack", ["Jett", "Cypher"])
        self.assertLess(res["coverage_score_pct"], 50.0)
        self.assertIn("Smoke", res["missing_utility_types"])
        self.assertIn("Recon", res["missing_utility_types"])

    def test_06_utility_engine_all_seven_vct_maps_supported(self):
        self.assertEqual(len(UTILITY_PLAYBOOK), 7)
        for m in UTILITY_PLAYBOOK:
            out = analyze_utility_plan(m, "Attack")
            self.assertEqual(out["map"], m)
            self.assertGreaterEqual(len(out["nodes"]), 2)

    def test_07_utility_engine_rejects_unknown_map(self):
        with self.assertRaises(ValueError):
            analyze_utility_plan("Icebox", "Attack")

    def test_08_operator_threat_thresholds(self):
        low = evaluate_operator_threat("Ascent", OPERATOR_CREDIT_MIN - 100, ["Jett"], 0)
        self.assertEqual(low["threat_tier"], "LOW")
        elev = evaluate_operator_threat("Ascent", OPERATOR_CREDIT_MIN, ["Jett"], 1)
        self.assertEqual(elev["threat_tier"], "ELEVATED")
        crit = evaluate_operator_threat("Ascent", OPERATOR_HEAVY_SHIELD_MIN, ["Jett"], 5)
        self.assertEqual(crit["threat_tier"], "CRITICAL")
        mod = evaluate_operator_threat("Bind", OPERATOR_HEAVY_SHIELD_MIN, ["Brimstone", "Fade"], 0)
        self.assertEqual(mod["threat_tier"], "MODERATE")

    def test_09_dossier_markdown_contains_all_sections(self):
        util = analyze_utility_plan("Haven", "Attack", ["Omen", "Sova"])
        op = evaluate_operator_threat("Haven", 6000, ["Jett"], 4)
        series = parse_grid_valorant_series(SAMPLE_SERIES_PRESETS["vct-c9-sen-ascent"])
        md = build_scouting_dossier_md("Haven", "Attack", util, op, series)
        self.assertIn("ValoPulse C9", md)
        self.assertIn("Haven", md)
        self.assertIn("CRITICAL", md)
        self.assertIn("| OXY | Cloud9 |", md)

    def test_10_http_server_endpoints_end_to_end(self):
        ValoPulseHandler.allow_live_catalog = False
        srv = create_server("127.0.0.1", 0)
        port = srv.server_address[1]
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            base = f"http://127.0.0.1:{port}"

            with opener.open(f"{base}/api/health", timeout=5) as r:
                self.assertEqual(json.loads(r.read().decode())["status"], "ok")

            with opener.open(f"{base}/api/maps", timeout=5) as r:
                maps_data = json.loads(r.read().decode())
                self.assertEqual(len(maps_data["maps"]), 7)

            req = urllib.request.Request(
                f"{base}/api/dossier",
                data=json.dumps({"map": "Ascent", "side": "Attack", "enemy_credits": 5900, "enemy_agents": ["Jett"]}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req, timeout=5) as r:
                dos = json.loads(r.read().decode())
                self.assertIn("CRITICAL", dos["markdown"])

            bad_req = urllib.request.Request(
                f"{base}/api/scouting/analyze",
                data=json.dumps({"map": "NoSuchMap"}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                opener.open(bad_req, timeout=5)
            self.assertEqual(ctx.exception.code, 400)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_11_utility_defense_mode_on_ascent_flags_gaps(self):
        res = analyze_utility_plan("Ascent", "Defense", ["Jett", "Sova"])
        self.assertEqual(res["side"], "Defense")
        self.assertEqual(res["coverage_score_pct"], 0.0)
        self.assertIn("Sentinel", res["missing_utility_types"])
        self.assertIn("Smoke", res["missing_utility_types"])

    def test_12_utility_defense_mode_balanced_with_cypher_and_omen(self):
        res = analyze_utility_plan("Ascent", "Defense", ["Cypher", "Omen", "Killjoy"])
        self.assertIn("Sentinel", res["present_utility_types"])
        self.assertGreaterEqual(len(res["matched_nodes"]), 2)

    def test_13_grid_series_player_kd_and_fk_diff_math(self):
        parsed = parse_grid_valorant_series(SAMPLE_SERIES_PRESETS["vct-c9-sen-ascent"])
        top = parsed["players"][0]
        self.assertEqual(top["name"], "OXY")
        self.assertEqual(top["fk_diff"], 4)
        self.assertAlmostEqual(top["kd"], 1.71, places=2)

    def test_14_http_server_post_operator_and_grid_ingest(self):
        ValoPulseHandler.allow_live_catalog = False
        srv = create_server("127.0.0.1", 0)
        port = srv.server_address[1]
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            base = f"http://127.0.0.1:{port}"
            req1 = urllib.request.Request(
                f"{base}/api/operator/profile",
                data=json.dumps({"map": "Haven", "enemy_credits": 4700, "enemy_agents": ["Jett"]}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req1, timeout=5) as r:
                self.assertEqual(json.loads(r.read().decode())["threat_tier"], "ELEVATED")

            req2 = urllib.request.Request(
                f"{base}/api/grid/ingest",
                data=json.dumps(SAMPLE_SERIES_PRESETS["vct-c9-sen-ascent"]).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req2, timeout=5) as r:
                self.assertEqual(json.loads(r.read().decode())["game_count"], 2)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_15_operator_zero_credits_clamped_safely(self):
        res = evaluate_operator_threat("Pearl", -500, [], 0)
        self.assertEqual(res["enemy_credits"], 0)
        self.assertEqual(res["threat_tier"], "LOW")
        self.assertGreaterEqual(len(res["counter_protocols"]), 1)


if __name__ == "__main__":
    unittest.main()
