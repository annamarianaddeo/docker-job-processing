from fastapi import FastAPI
from datetime import datetime
from pathlib import Path
import json

app = FastAPI()

SHARED_DIR = Path("/shared")
JOBS_DIR = SHARED_DIR / "jobs"
JOBS_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/")
def root():
    return {"message": "API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/submit")
def submit_job(n_rows: int = 100):
    job_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    job_data = {
        "job_id": job_id,
        "n_rows": n_rows
    }

    job_file = JOBS_DIR / f"{job_id}.json"
    job_file.write_text(json.dumps(job_data, indent=2))

    return {
        "status": "queued",
        "job_id": job_id,
        "n_rows": n_rows
    }