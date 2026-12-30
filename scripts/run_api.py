"""Day 13: start the API with automatic reload (it restarts when you save a .py file).

    python scripts/run_api.py              # http://127.0.0.1:8000/docs
    python scripts/run_api.py --port 8001  # if 8000 is busy
Stop it with Ctrl+C.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import uvicorn

# The guard matters: with reload=True, uvicorn starts a second Python process that imports this file again.
# Without "if __name__ == '__main__'", that process would start yet another server (Windows and Mac crash).
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    print(f"Swagger UI: http://127.0.0.1:{a.port}/docs     (stop with Ctrl+C)")
    uvicorn.run(
        "copilot.api.main:app",
        host="127.0.0.1",
        port=a.port,
        reload=True,
        reload_dirs=[str(ROOT / "src")],
        app_dir=str(ROOT / "src"),
    )
