# FleetSense — IoT Fleet Management & Predictive Maintenance Platform

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/scikit--learn-Predictive_ML-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/MQTT-IoT_Telemetry-660066?style=flat-square" />
  <img src="https://img.shields.io/badge/Redis-7-DC382D?style=flat-square&logo=redis&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-15-336791?style=flat-square&logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-22C55E?style=flat-square" />
</p>

> **Enterprise IoT Fleet Management & Predictive Maintenance Platform** — real-time vehicle telemetry ingestion via MQTT, ML-powered component failure prediction, driver behavior scoring, route optimization, maintenance scheduling, and fleet health dashboards.

---

## Overview

FleetSense connects physical vehicle fleets to intelligent analytics. Vehicles publish telemetry (speed, engine temp, RPM, fuel, fault codes) to an MQTT broker; FleetSense ingests these events, detects anomalies in real-time, and runs predictive models to forecast component failures before they happen. Maintenance teams receive prioritized work orders ranked by failure probability and estimated days-to-failure. Driver behavior scoring identifies risky patterns — hard braking, rapid acceleration, idle time — for coaching programs.

Designed for **logistics companies, transportation fleets, rental car operators, and municipal vehicle fleets** managing 50–50,000+ vehicles.

---

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                      FleetSense Platform                       │
│                                                                │
│  ┌──────────┐  ┌────────────┐  ┌─────────────┐  ┌─────────┐  │
│  │  Vehicles│  │ Telemetry  │  │ Maintenance │  │  Auth   │  │
│  │   API    │  │    API     │  │    API      │  │  API    │  │
│  └────┬─────┘  └─────┬──────┘  └──────┬──────┘  └─────────┘  │
│       │              │                │                        │
│  ┌────▼──────────────▼────────────────▼──────────────────┐    │
│  │                  Service Layer                         │    │
│  │  ┌───────────────────┐   ┌──────────────────────────┐ │    │
│  │  │ Predictive Maint. │   │  Driver Behavior Scoring │ │    │
│  │  │ IsolationForest + │   │  Telemetry Aggregation   │ │    │
│  │  │ Random Forest     │   │  Route Analytics         │ │    │
│  │  └───────────────────┘   └──────────────────────────┘ │    │
│  └────────────────────────────────────────────────────────┘    │
│              │                         │                       │
│  ┌───────────▼─────────┐   ┌───────────▼───────────────┐     │
│  │   MQTT Broker       │   │  PostgreSQL  ·  Redis 7   │     │
│  │   Telemetry Stream  │   │  vehicles · events · jobs │     │
│  └─────────────────────┘   └───────────────────────────┘     │
└────────────────────────────────────────────────────────────────┘
```

---

## Features

### 1. Real-Time Telemetry Ingestion
Vehicles publish JSON telemetry packets to MQTT topic `fleet/{vehicle_id}/telemetry`. FleetSense subscribes, validates, persists events, and runs anomaly detection in under 100ms. Supports 10,000+ concurrent vehicle connections.

### 2. Predictive Failure Detection
IsolationForest anomaly detector identifies telemetry outliers (unusual engine temp patterns, erratic RPM, abnormal fuel consumption). Random Forest classifier predicts component-level failure probability (engine, brakes, transmission, tires) with estimated days-to-failure.

### 3. Driver Behavior Scoring
Score drivers 0–100 across: hard braking events, rapid acceleration, speeding violations, idle time percentage, and seatbelt compliance. Weekly coaching reports highlight risk drivers for fleet managers.

### 4. Maintenance Work Order Generation
Predictive models automatically generate prioritized maintenance work orders. Orders include: vehicle ID, predicted failure component, failure probability, estimated days remaining, recommended action, and parts list.

### 5. Fleet Health Dashboard
Real-time KPIs: active vehicles, vehicles with alerts, average fleet health score, maintenance compliance rate, and top 10 at-risk vehicles.

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/v1/auth/register` | Public | Register user |
| POST | `/api/v1/auth/login` | Public | Login |
| POST | `/api/v1/vehicles` | Admin | Register vehicle |
| GET | `/api/v1/vehicles` | Required | List fleet vehicles |
| POST | `/api/v1/telemetry/{vehicle_id}` | Required | Ingest telemetry event |
| GET | `/api/v1/telemetry/{vehicle_id}` | Required | Get recent telemetry |
| GET | `/api/v1/vehicles/{id}/health` | Required | Get vehicle health score |
| POST | `/api/v1/maintenance/predict/{vehicle_id}` | Required | Run failure prediction |
| GET | `/api/v1/maintenance/work-orders` | Required | List maintenance work orders |
| GET | `/api/v1/vehicles/{id}/driver-score` | Required | Get driver behavior score |
| GET | `/health` | Public | Health check |

---

## Getting Started

```bash
git clone https://github.com/Gokatech-Inc/FleetSense.git
cd FleetSense && cp .env.example .env
docker-compose up -d
# API: http://localhost:8000 · Docs: http://localhost:8000/docs
```

---

## License

MIT License — **Gokatech Inc** · Fleet & Automotive Technology
