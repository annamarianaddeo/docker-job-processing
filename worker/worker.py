import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SHARED_DIR = Path("/shared")
JOBS_DIR = SHARED_DIR / "jobs"
OUTPUTS_DIR = SHARED_DIR / "outputs"
LOGS_DIR = SHARED_DIR / "logs"
DONE_DIR = SHARED_DIR / "done"

for directory in [JOBS_DIR, OUTPUTS_DIR, LOGS_DIR, DONE_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


def process_job(job_file: Path) -> None:
    with open(job_file, "r") as f:
        job = json.load(f)

    job_id = job["job_id"]
    n_rows = int(job["n_rows"])

    rng = np.random.default_rng(42)
    x = rng.normal(loc=0, scale=1, size=n_rows)
    y = 2 * x + rng.normal(loc=0, scale=0.5, size=n_rows)

    df = pd.DataFrame({"x": x, "y": y})

    csv_path = OUTPUTS_DIR / f"{job_id}.csv"
    df.to_csv(csv_path, index=False)

    plt.figure(figsize=(6, 4))
    plt.scatter(df["x"], df["y"], s=12)
    plt.title(f"Job {job_id}")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.tight_layout()

    png_path = OUTPUTS_DIR / f"{job_id}.png"
    plt.savefig(png_path, dpi=150)
    plt.close()

    log_path = LOGS_DIR / f"{job_id}.log"
    log_path.write_text(
        f"Processed job: {job_id}\n"
        f"Rows: {n_rows}\n"
        f"CSV output: {csv_path.name}\n"
        f"PNG output: {png_path.name}\n"
    )

    done_path = DONE_DIR / f"{job_id}.done"
    done_path.write_text("completed")

    job_file.unlink()


print("Worker started. Waiting for jobs...")

while True:
    job_files = list(JOBS_DIR.glob("*.json"))
    for job_file in job_files:
        print(f"Processing {job_file.name}")
        process_job(job_file)

    time.sleep(1)