# Real-Time Sentiment Analysis Platform

A **Dockerized, microservices-based real-time sentiment analysis system** that ingests text data, processes it asynchronously, stores sentiment insights, and exposes them via APIs and a web frontend.

This project demonstrates backend architecture, asynchronous processing, container orchestration, and clean service separation.

---

## Features

- Real-time sentiment analysis
- Asynchronous processing using Redis
- Microservices architecture
- REST APIs built with FastAPI
- Docker & Docker Compose based deployment
- PostgreSQL for persistent storage
- React (Vite) frontend
- Background workers for scalability
- Health checks and service dependency management

---

## Architecture Overview

The platform consists of the following services:

- **Frontend** -React UI for viewing sentiment data
- **Backend** - FastAPI service exposing APIs
- **Ingester** - Ingests incoming text data
- **Worker** - Processes sentiment asynchronously
- **PostgreSQL** - Persistent data storage
- **Redis** - Message queue & cache

Refer to [`ARCHITECTURE.md`](ARCHITECTURE.md) for a detailed system design.

---

## Project Structure

sentiment-platform/
│
├── backend/
│ ├── api/
│ ├── models/
│ ├── services/
│ ├── tests/
│ ├── main.py
│ ├── Dockerfile
│ └── requirements.txt
│
├── frontend/
│ ├── src/
│ ├── public/
│ ├── Dockerfile
│ └── package.json
│
├── ingester/
│ ├── ingester.py
│ ├── Dockerfile
│ └── requirements.txt
│
├── worker/
│ ├── worker.py
│ ├── processor.py
│ ├── Dockerfile
│ └── requirements.txt
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── ARCHITECTURE.md
└── README.md


---

## Tech Stack

| Layer        | Technology |
|-------------|------------|
| Frontend    | React, Vite |
| Backend     | FastAPI, Python |
| Database    | PostgreSQL |
| Messaging   | Redis |
| ORM         | SQLAlchemy (Async) |
| Containers  | Docker, Docker Compose |
| Testing     | Pytest |

---

## Getting Started

### 1. Prerequisites

- Docker
- Docker Compose
- Node.js (only if running frontend locally)

---

### 2️. Environment Setup

Create a `.env` file based on the example:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=sentiment_db
DATABASE_URL=postgresql+asyncpg://postgres:postgres@postgres:5432/sentiment_db
REDIS_URL=redis://redis:6379
```
### 3️. Run the Application
docker-compose up --build
### 4️. Access Services
Service	URL
Frontend	http://localhost:3000

Backend API	http://localhost:8000

API Docs	http://localhost:8000/docs

API Endpoints
Health Check
GET /api/health

Fetch Posts
Sentiment Distribution
GET /api/sentiment/distribution?period=day

Sentiment Aggregation
GET /api/sentiment/aggregate?period=day

#### Testing

Run backend tests with coverage:

docker-compose exec backend pytest --cov --cov-report=term-missing

#### Dockerized Services

Each service runs in its own container

Startup order handled using depends_on

Persistent volumes used for PostgreSQL and Redis

Isolated Docker bridge network for inter-service communication

#### Scalability

Worker service can be horizontally scaled

Redis decouples ingestion and processing

Stateless services enable easy replication

#### Security & Configuration

Sensitive data stored in .env (excluded from git)

.env.example provided for reference

No secrets committed to the repository

#### Documentation

ARCHITECTURE.md
 - Detailed system design

API documentation available via Swagger UI

#### Status

✔ Fully containerized
✔ Modular microservices
✔ Async processing
✔ Submission-ready

#### Author

Vyshnavi Kaki

---

