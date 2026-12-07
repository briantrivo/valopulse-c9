"""Zero-dependency HTTP tactical War Room & REST API server for ValoPulse C9."""

from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .grid_val_adapter import SAMPLE_SERIES_PRESETS, parse_grid_valorant_series
from .operator_profiler import build_scouting_dossier_md, evaluate_operator_threat
from .utility_engine import UTILITY_PLAYBOOK, analyze_utility_plan
from .valorant_catalog import load_catalog

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


class ValoPulseHandler(BaseHTTPRequestHandler):
    """Serve interactive War Room UI and VALORANT scouting JSON endpoints."""

    allow_live_catalog = True

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, status: int, data: Any) -> None:
        raw = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self) -> None:  # noqa: N802
        self._send_json(HTTPStatus.NO_CONTENT, {})

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/health":
            self._send_json(HTTPStatus.OK, {"status": "ok", "service": "valopulse-c9"})
            return
        if path == "/api/catalog":
            self._send_json(HTTPStatus.OK, load_catalog(allow_live=self.allow_live_catalog))
            return
        if path == "/api/maps":
            self._send_json(HTTPStatus.OK, {"maps": list(UTILITY_PLAYBOOK.keys())})
            return
        if path == "/api/presets":
            summary = parse_grid_valorant_series(SAMPLE_SERIES_PRESETS["vct-c9-sen-ascent"])
            self._send_json(HTTPStatus.OK, summary)
            return

        target = WEB_DIR / ("index.html" if path in ("/", "") else path.lstrip("/"))
        if target.is_file():
            ctype, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", ctype or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Unknown path: {path}"})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        try:
            body = self._read_json()
        except Exception as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Invalid JSON body: {exc}"})
            return

        try:
            if path == "/api/scouting/analyze":
                res = analyze_utility_plan(
                    map_name=str(body.get("map", "Ascent")),
                    side=str(body.get("side", "Attack")),
                    agents=body.get("agents"),
                )
                self._send_json(HTTPStatus.OK, res)
                return

            if path == "/api/operator/profile":
                res = evaluate_operator_threat(
                    map_name=str(body.get("map", "Ascent")),
                    enemy_credits=int(body.get("enemy_credits", 5200)),
                    enemy_agents=body.get("enemy_agents"),
                    historical_op_kills=int(body.get("historical_op_kills", 3)),
                )
                self._send_json(HTTPStatus.OK, res)
                return

            if path == "/api/grid/ingest":
                res = parse_grid_valorant_series(body)
                self._send_json(HTTPStatus.OK, res)
                return

            if path == "/api/dossier":
                map_name = str(body.get("map", "Ascent"))
                side = str(body.get("side", "Attack"))
                util = analyze_utility_plan(map_name, side, body.get("agents"))
                op = evaluate_operator_threat(
                    map_name,
                    int(body.get("enemy_credits", 5800)),
                    body.get("enemy_agents"),
                    int(body.get("historical_op_kills", 5)),
                )
                series = parse_grid_valorant_series(SAMPLE_SERIES_PRESETS["vct-c9-sen-ascent"])
                md = build_scouting_dossier_md(map_name, side, util, op, series)
                self._send_json(HTTPStatus.OK, {"markdown": md, "utility": util, "operator": op})
                return
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Unknown endpoint: {path}"})


def create_server(host: str = "127.0.0.1", port: int = 8792) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), ValoPulseHandler)


if __name__ == "__main__":
    srv = create_server()
    print("ValoPulse C9 Tactical War Room listening on http://127.0.0.1:8792")
    srv.serve_forever()
