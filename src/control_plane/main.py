from fastapi import FastAPI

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
