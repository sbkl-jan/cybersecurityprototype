# SentinelAI - AI-Driven Cyber Resilience Platform for CNI

SentinelAI is an enterprise-grade cyber resilience platform designed to protect Critical National Infrastructure (CNI) sectors (e.g., Power Grid, Water Treatment, Smart Cities) from advanced threats using AI-driven detection, prediction, and automated incident response (SOAR).

## Project Structure
- `backend/`: FastAPI Python backend for core logic, DB persistence, and API gateway routing.
- `frontend/`: React TypeScript Vite UI with custom tailwind themes, Recharts, and React Flow.
- `ai_services/`: Custom machine learning models (Isolation Forest, AutoEncoders, LSTM, and LLM-based RAG engines).
- `infra/`: Local environment compose configuration, Kubernetes descriptors, and Nginx setups.

## Step 1: Base Setup & DB Initialization

### Prerequisites
1. **Docker & Docker Compose**: Installed and running locally.
2. **Python 3.10+**: Set up locally (virtual environment recommended).

### Running Databases Locally
To spin up PostgreSQL, MongoDB, Redis, and pgAdmin, run:
```bash
docker-compose -f infra/docker-compose.yml up -d
```

### Running Backend API Server
1. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   # Windows:
   .\venv\Scripts\activate
   # Linux/MacOS:
   source venv/bin/activate
   ```
2. Install Python dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```
3. Set path context and run the development server:
   ```bash
   $env:PYTHONPATH="backend"
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
4. Access the API documentation at:
   [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Running Tests
To run the automated tests:
```bash
$env:PYTHONPATH="backend"
pytest backend/app/tests
```
