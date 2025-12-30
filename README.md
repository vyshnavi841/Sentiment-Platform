\# Real-Time Sentiment Analysis Platform



A full-stack system that ingests social media posts in real time, performs AI-powered sentiment and emotion analysis, and exposes live analytics through REST APIs, WebSockets, and a React dashboard.



---



\## Features



\- Real-time ingestion via Redis Streams

\- AI-based sentiment + emotion analysis (HuggingFace + LLM fallback)

\- PostgreSQL for structured storage

\- Redis for caching and streaming

\- FastAPI backend with REST + WebSocket APIs

\- React dashboard with live charts

\- Alert system for negative sentiment spikes

\- Fully containerized using Docker Compose

\- Tested with Pytest



---



\##  Tech Stack



| Layer | Technology |

|------|-----------|

| Frontend | React (Vite), Recharts |

| Backend | FastAPI |

| Database | PostgreSQL |

| Cache \& Streams | Redis |

| AI Models | HuggingFace Transformers |

| Containerization | Docker + Docker Compose |

| Testing | Pytest |



---



\## How to Run



\### 1. Clone the repository

```bash

git clone <your-repo-url>

cd sentiment-platform



