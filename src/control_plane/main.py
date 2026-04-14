from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

app = FastAPI(title="RoubinClaude Control Plane")


@app.get("/")
def read_root() -> dict[str, str]:
    return {
        "name": "roubinclaude",
        "service": "control-plane",
        "version": "0.1.0",
    }


@app.get("/healthz")
def read_health() -> dict[str, str]:
    return {"status": "ok", "service": "control-plane"}


@app.get("/metrics")
def read_metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
