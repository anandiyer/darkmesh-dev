
import os
import time
from typing import Any, Dict, List

import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware


RELAY_URL = os.environ.get("DARKMESH_RELAY_URL", "http://127.0.0.1:9000").rstrip("/")
RELAY_KEY = os.environ.get("DARKMESH_RELAY_KEY", "")
ACTIVE_WINDOW_SECONDS = int(os.environ.get("DARKMESH_ACTIVE_WINDOW_SECONDS", "90"))

app = FastAPI(title="darkmesh.dev API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _relay_headers() -> Dict[str, str]:
    if not RELAY_KEY:
        raise HTTPException(status_code=500, detail="DARKMESH_RELAY_KEY missing")
    return {"X-Darkmesh-Key": RELAY_KEY}


def _relay_get(path: str) -> Dict[str, Any]:
    try:
        resp = requests.get(f"{RELAY_URL}{path}", headers=_relay_headers(), timeout=5)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"relay request failed: {exc}") from exc


@app.get("/api/network/summary")
def network_summary() -> Dict[str, Any]:
    now = time.time()

    health = _relay_get("/darkmesh/relay/health")
    nodes_payload = _relay_get("/darkmesh/relay/nodes")
    nodes = nodes_payload.get("nodes", [])

    active = 0
    for node in nodes:
        last_seen = float(node.get("last_seen", 0))
        if now - last_seen <= ACTIVE_WINDOW_SECONDS:
            active += 1

    return {
        "timestamp": int(now),
        "active_window_seconds": ACTIVE_WINDOW_SECONDS,
        "active_nodes": active,
        "registered_nodes": len(nodes),
        "stale_nodes": max(0, len(nodes) - active),
        "open_posts": int(health.get("posts", 0)),
    }


@app.get("/api/network/nodes")
def network_nodes() -> Dict[str, List[Dict[str, Any]]]:
    now = time.time()
    payload = _relay_get("/darkmesh/relay/nodes")
    rows = []
    for node in payload.get("nodes", []):
        last_seen = float(node.get("last_seen", 0))
        age_seconds = max(0.0, now - last_seen)
        status = "active" if age_seconds <= ACTIVE_WINDOW_SECONDS else "stale"
        rows.append(
            {
                "node_id": node.get("node_id"),
                "url": node.get("url"),
                "capabilities": node.get("capabilities", []),
                "last_seen": last_seen,
                "age_seconds": round(age_seconds, 1),
                "status": status,
            }
        )

    rows.sort(key=lambda r: (r["status"] != "active", r["age_seconds"]))
    return {"nodes": rows}
