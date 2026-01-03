# Architecture Overview – Real-Time Sentiment Analysis Platform

## 1. System Overview

This project implements a **real-time sentiment analysis platform** using a **microservices-based architecture**, orchestrated via Docker Compose.  
The system ingests text data, processes it asynchronously for sentiment analysis, stores results, and exposes them through APIs and a web frontend.

The architecture is designed to be:
- Scalable
- Fault-tolerant
- Asynchronous
- Easy to deploy using containers

---

## 2. High-Level Architecture

The platform consists of **six core services**:

1. **Frontend** – User interface (React + Vite)
2. **Backend API** – REST APIs and WebSocket endpoints (FastAPI)
3. **Ingester** – Data ingestion service
4. **Worker** – Background sentiment processing service
5. **PostgreSQL** – Persistent relational database
6. **Redis** – Message queue and caching layer

All services communicate over a shared Docker bridge network.

---

## 3. Service Responsibilities

### 3.1 Frontend Service
- Built using **React (Vite)**
- Provides UI for viewing sentiment data
- Communicates with backend via HTTP/WebSockets
- Runs independently in its own container

**Port:** `3000`

---

### 3.2 Backend Service
- Built using **FastAPI**
- Exposes REST endpoints:
  - `/api/health`
  - `/api/posts`
  - `/api/sentiment/distribution`
  - `/api/sentiment/aggregate`
- Handles WebSocket connections for real-time updates
- Reads processed sentiment data from PostgreSQL
- Publishes tasks/events to Redis

**Port:** `8000`

---

### 3.3 Ingester Service
- Responsible for ingesting incoming text or social media posts
- Pushes raw data into Redis queues
- Acts as the entry point for new data into the system
- Decouples ingestion from processing

---

### 3.4 Worker Service
- Runs asynchronously in the background
- Consumes messages from Redis
- Performs sentiment analysis using the sentiment analysis service
- Stores results in PostgreSQL
- Designed for horizontal scalability

---

### 3.5 PostgreSQL
- Primary persistent datastore
- Stores:
  - Social media posts
  - Sentiment labels
  - Confidence scores
  - Timestamps
- Uses Docker volumes for data persistence

---

### 3.6 Redis
- Used as:
  - Message queue between ingester and worker
  - Lightweight cache
- Enables asynchronous processing and decoupling of services

---

## 4. Data Flow

1. **Data Ingestion**
   - Ingester receives new text data
   - Pushes messages to Redis

2. **Asynchronous Processing**
   - Worker consumes messages from Redis
   - Performs sentiment analysis
   - Stores results in PostgreSQL

3. **Data Access**
   - Backend queries PostgreSQL
   - Aggregates and serves data via REST APIs

4. **Presentation**
   - Frontend fetches data from backend
   - Displays sentiment insights to users

---

## 5. Technology Stack

| Layer        | Technology |
|-------------|------------|
| Frontend    | React, Vite |
| Backend     | FastAPI, Python |
| Messaging   | Redis |
| Database    | PostgreSQL |
| Containers  | Docker, Docker Compose |
| Testing     | Pytest |
| ORM         | SQLAlchemy (Async) |

---

## 6. Deployment Strategy

- All services are containerized using Docker
- Docker Compose orchestrates:
  - Service startup order
  - Networking
  - Environment configuration
- Environment variables are managed via `.env` (excluded from version control)
- Persistent data is stored using Docker volumes

---

## 7. Scalability & Fault Tolerance

- Worker service can be horizontally scaled
- Redis decouples ingestion from processing
- PostgreSQL ensures reliable persistence
- Health checks ensure dependent services start safely

---

## 8. Testing & Quality

- Unit and integration tests written using Pytest
- API endpoints and service logic are covered
- Code coverage reports generated using pytest-cov
- Focus is on correctness, reliability, and architectural clarity

---

## 9. Design Principles

- Separation of concerns
- Loose coupling via message queues
- Asynchronous processing
- Container-first deployment
- Clear service boundaries

---

**This architecture ensures a robust, scalable, and production-aligned real-time sentiment analysis platform.**
