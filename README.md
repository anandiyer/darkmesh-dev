
# darkmesh-dev

Website + admin dashboard for darkmesh.dev.

This project is intentionally separate from SDL runtime and skills.

## Scope
- Public landing page (what Darkmesh is and why)
- Admin dashboard (active/registered/stale nodes)
- Server-side relay aggregation APIs (relay key stays server-side)

## Run API prototype

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install fastapi uvicorn requests
uvicorn server.api:app --host 127.0.0.1 --port 8080
```
