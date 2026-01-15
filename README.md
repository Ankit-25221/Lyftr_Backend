🚀 Overview

This project implements a production-ready webhook ingestion backend using FastAPI, Docker, and SQLite.

The service securely receives webhook events, validates them using HMAC-SHA256, stores messages in an idempotent way, exposes query and analytics APIs, and provides health checks and structured logging.

The system is fully Dockerized, easy to run locally, and designed following real-world backend best practices.

🛠️ Tech Stack

Python 3.11

FastAPI — API framework

Uvicorn — ASGI server

SQLAlchemy — Database ORM

SQLite — Persistent storage

Docker & Docker Compose

Pydantic — Request validation

✨ Features

🔐 Secure Webhook Authentication

HMAC-SHA256 signature verification

Environment-based secret configuration

♻️ Idempotent Webhook Processing

Duplicate messages prevented using message_id primary key

📥 Payload Validation

Phone numbers validated (E.164 format)

Timestamp validated (ISO-8601 UTC)

Text length capped at 4096 characters

🗄️ Persistent Storage

SQLite database with Docker volume

Automatic schema creation on startup

📊 APIs

List messages with pagination & filters

Aggregated statistics endpoint

🧾 Structured JSON Logging

Request ID per request

Latency tracking

Result tracking (created, duplicate, invalid_signature)

🩺 Health Checks

Liveness & readiness endpoints for monitoring

📂 Project Structure
lyftr-backend
│
├── app
│   ├── __init__.py
│   ├── main.py            # FastAPI application & routes
│   ├── config.py          # Environment configuration
│   ├── models.py          # Database schema
│   ├── schemas.py         # Request validation
│   ├── storage.py         # Database operations
│   └── logging_utils.py   # JSON logging middleware
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md

⚙️ Setup & Run Instructions
Docker
Docker Compose

🩺 Health Check Endpoints
Endpoint	Purpose
/health/live	Application is running
/health/ready	Database & configuration ready

🔐 Webhook API
POST /webhook

Receives incoming webhook messages.

Headers
Header	Description
Content-Type	application/json
x-signature	HMAC-SHA256 signature


Conclusion

This project demonstrates a production-grade backend service with proper security, validation, persistence, and observability.
It follows best practices commonly used in real-world backend systems.