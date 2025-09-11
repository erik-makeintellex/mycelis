#!/usr/bin/env python3
"""
Debug health endpoint to isolate the issue
"""
import sys
sys.path.append('/home/erik/MakeIntellex/Projects/mycelis/backend')

from fastapi import FastAPI
from pydantic import BaseModel
import time

app = FastAPI()

class HealthStatus(BaseModel):
    status: str
    timestamp: float
    service: str

@app.get("/test")
async def test_endpoint():
    return HealthStatus(
        status="healthy",
        timestamp=time.time(),
        service="test"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)