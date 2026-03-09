# Docker Job Processing System

## Project Overview
This project implements a distributed job processing system using Docker containers. It consists of two communicating services: an API container running FastAPI that receives job submissions and a worker container that processes these jobs asynchronously. The containers communicate through a shared volume where the API writes job files and the worker reads them, generating CSV data files, PNG scatter plots, and processing logs. This demonstrates container orchestration, inter-container communication via shared volumes, and reproducible data processing workflows.

## Prerequisites
- Docker ≥ 20.0
- Docker Compose ≥ 2.20
- Minimum 1GB available disk space

## Project Structure
```
docker-final-project/
├── docker-compose.yml       # Multi-container orchestration
├── api/
│   ├── Dockerfile           # API container definition
│   ├── app.py               # FastAPI application
│   └── requirements.txt     # Python dependencies
├── worker/
│   ├── Dockerfile           # Worker container definition
│   ├── worker.py            # Job processing script
│   └── requirements.txt     # Python dependencies
└── shared/                  # Shared volume between containers
    ├── jobs/                # Job queue directory
    ├── outputs/             # Generated CSV and PNG files
    ├── logs/                # Processing logs
    └── done/                # Completion markers
```

## Build and Run Instructions

### 1. Build and Start Containers
```bash
docker compose up --build
```

This command will:
- Build both Docker images (api and worker)
- Start both containers
- Create and mount the shared volume
- Expose the API on port 8000

### 2. Submit a Job
Open a new terminal and submit a job to generate 100 rows of data:
```bash
curl -X POST "http://localhost:8000/submit?n_rows=100"
```

Expected response:
```json
{
  "status": "queued",
  "job_id": "20260309_161705_554881",
  "n_rows": 100
}
```

### 3. Verify Outputs
The worker automatically processes jobs and generates outputs. Verify them with:

**Check CSV output:**
```bash
docker compose exec worker ls -lh /shared/outputs/*.csv
```

**View the CSV content:**
```bash
docker compose exec worker head -10 /shared/outputs/*.csv
```

**Check PNG plot:**
```bash
docker compose exec worker ls -lh /shared/outputs/*.png
```

**Verify log files:**
```bash
docker compose exec worker cat /shared/logs/*.log
```

**Check completion markers:**
```bash
docker compose exec worker ls -lh /shared/done/
```

**View outputs from host machine:**
```bash
ls -lh shared/outputs/
open shared/outputs/*.png  # macOS - opens the plot image
```

### 4. Check Container Status
```bash
docker compose ps
```

### 5. View Container Logs
```bash
# API logs
docker compose logs api

# Worker logs
docker compose logs worker

# Follow logs in real-time
docker compose logs -f
```

### 6. Stop Containers
```bash
docker compose down
```

To also remove volumes:
```bash
docker compose down -v
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### Root Endpoint
```bash
curl http://localhost:8000/
```

### Submit Job
```bash
curl -X POST "http://localhost:8000/submit?n_rows=500"
```

## How It Works

1. **API Container**: Runs a FastAPI server that accepts job submissions via HTTP POST requests
2. **Job Creation**: When a job is submitted, the API creates a JSON file in the shared `/shared/jobs` directory
3. **Worker Container**: Continuously monitors the jobs directory for new job files
4. **Processing**: The worker:
   - Reads job parameters
   - Generates synthetic data (linear relationship with noise)
   - Creates a scatter plot visualization
   - Saves CSV data and PNG plot to `/shared/outputs`
   - Writes processing logs to `/shared/logs`
   - Creates a completion marker in `/shared/done`
   - Deletes the processed job file
5. **Communication**: Containers communicate through the shared volume - no network ports needed between them

## Verification Commands Summary
```bash
# Submit a test job
curl -X POST "http://localhost:8000/submit?n_rows=200"

# Wait a few seconds for processing, then verify:
docker compose exec worker ls -lh /shared/outputs/
docker compose exec worker cat /shared/logs/*.log
docker compose exec worker wc -l /shared/outputs/*.csv
```

## Troubleshooting

### Issue: Containers won't start
**Solution**: Ensure Docker Desktop is running and you have sufficient resources allocated (at least 2GB RAM).

### Issue: Permission denied on shared volume
**Solution for macOS**: 
- Ensure the `shared/` directory exists before running `docker compose up`
- Docker Desktop on macOS should handle permissions automatically
- If issues persist, try: `chmod -R 777 shared/`

**Solution for Linux**:
```bash
sudo chown -R $USER:$USER shared/
chmod -R 755 shared/
```

### Issue: API not responding
**Solution**:
```bash
# Check if API container is running
docker compose ps

# Check API logs for errors
docker compose logs api

# Verify port 8000 is not in use
lsof -i :8000
```

### Issue: Worker not processing jobs
**Solution**:
```bash
# Check worker logs
docker compose logs worker

# Verify job file was created
docker compose exec worker ls -lh /shared/jobs/

# Check worker container status
docker compose ps worker
```

### Issue: Output files not visible on host
**Solution**: The shared volume is mounted from `./shared` on the host to `/shared` in containers. Files should appear immediately in the local `shared/` directory.

### Issue: "No such file or directory" errors
**Solution**: Ensure you're running commands from the project root directory where `docker-compose.yml` is located.

### Issue: Port 8000 already in use
**Solution**: Stop any other services using port 8000 or modify the port mapping in docker-compose.yml:
```yaml
ports:
  - "8001:8000"  # Use port 8001 on host instead
```

## Compatibility Notes

- **Tested on**: macOS M1 (Apple Silicon)
- **Compatible with**: Linux (x86_64, ARM64), Windows with WSL2
- **Python version**: 3.12 (specified in Dockerfiles)
- **Architecture**: Multi-platform (Python images support both x86_64 and ARM64)

## Technical Details

- **Base Images**: `python:3.12-slim` for minimal footprint
- **API Framework**: FastAPI with Uvicorn ASGI server
- **Data Processing**: Pandas, NumPy for data generation
- **Visualization**: Matplotlib for scatter plots
- **Communication Method**: Shared volume (file-based message passing)
- **Job Format**: JSON files with job_id and parameters
- **Output Formats**: CSV (data), PNG (plots), TXT (logs)

## Development

To make changes to the code:

1. Edit the Python files (`app.py` or `worker.py`)
2. Rebuild and restart:
   ```bash
   docker compose up --build
   ```

To run in detached mode (background):
```bash
docker compose up -d --build
```

## Clean Up

Remove all containers, networks, and dangling images:
```bash
docker compose down --rmi all
rm -rf shared/jobs/* shared/outputs/* shared/logs/* shared/done/*
```
