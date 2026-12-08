from fastapi import FastAPI, HTTPException

from .engine import run_scan
from .models import ScanRequest
from .safety import UnsafeTarget
app=FastAPI(title="SiteGuard Audit API",version="0.1.0",description="Passive website screening; not legal advice or certification.")
@app.get("/health")
async def health(): return {"status":"ok","service":"siteguard-audit","version":"0.1.0"}
@app.post("/api/v1/scans")
async def create_scan(request: ScanRequest):
    try: return await run_scan(request)
    except UnsafeTarget as e: raise HTTPException(status_code=400,detail=str(e)) from e
    except Exception as e: raise HTTPException(status_code=502,detail="Scan failed; check target reachability.") from e
