# IoT Platform - Project Summary

Complete IoT platform inspired by ThingsBoard, built with Python (FastAPI) and React (npm).

## 📊 Project Statistics

- **Total Files**: 180+
- **Backend (Python)**: 77 files
- **Frontend (TypeScript/React)**: 87 files

## 🏗️ Architecture

### Backend Stack
- **Framework**: FastAPI 0.104+
- **ORM**: SQLAlchemy 2.0 (async)
- **Database**: PostgreSQL 15 + TimescaleDB
- **Cache/Queue**: Redis 7
- **Task Processing**: Celery
- **MQTT**: Paho-MQTT client
- **Auth**: JWT with python-jose, bcrypt

### Frontend Stack
- **Framework**: React 18
- **Language**: TypeScript 5
- **State Management**: Redux Toolkit + Redux Persist
- **UI Library**: Material-UI (MUI) v5
- **Routing**: React Router v6
- **Charts**: Recharts
- **HTTP Client**: Axios
- **Build Tool**: Vite

## 📁 Project Structure

```
iot/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/    # REST API (12 endpoints)
│   │   ├── core/                # Config, security, database
│   │   ├── models/              # SQLAlchemy models (12 models)
│   │   ├── schemas/             # Pydantic schemas (13 schemas)
│   │   ├── services/            # Business logic (12 services)
│   │   ├── rule_engine/         # Rule processing engine
│   │   ├── transport/           # MQTT/HTTP handlers
│   │   └── tasks/               # Celery background tasks
│   ├── alembic/                 # Database migrations
│   ├── tests/                   # Pytest test suite
│   └── scripts/                 # Utility scripts
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── shared/          # Reusable components (6)
│   │   │   └── widgets/         # Dashboard widgets (5)
│   │   ├── pages/               # Page components (14 pages)
│   │   ├── store/slices/        # Redux slices (9 slices)
│   │   ├── services/            # API services (3 services)
│   │   ├── hooks/               # Custom hooks (3 files)
│   │   ├── layouts/             # Layout components (2)
│   │   ├── types/               # TypeScript interfaces
│   │   ├── utils/               # Utilities
│   │   └── theme/               # MUI theme
│   └── public/                  # Static assets
├── mqtt/config/                 # Mosquitto configuration
├── docker-compose.yml           # Docker orchestration
└── start.sh                     # Startup script
```

## 🔧 Backend Components

### Models (12)
- User, Customer, Device, Asset
- Alarm, Dashboard, RuleChain, RuleNode
- Relation, Tenant, Timeseries, Attribute

### API Endpoints (12)
- `/api/v1/auth` - Authentication
- `/api/v1/users` - User management
- `/api/v1/customers` - Customer CRUD
- `/api/v1/devices` - Device management
- `/api/v1/assets` - Asset management
- `/api/v1/alarms` - Alarm handling
- `/api/v1/dashboards` - Dashboard CRUD
- `/api/v1/rule-chains` - Rule chain config
- `/api/v1/telemetry` - Telemetry data
- `/api/v1/relations` - Entity relations
- `/api/v1/tenants` - Multi-tenancy
- `/api/v1/ws` - WebSocket

### Services (12)
Business logic layer for all entities with full CRUD operations.

### Rule Engine
- Message processing pipeline
- Filter, Transform, Action nodes
- Celery-based async execution

### Transport Layer
- MQTT client for device communication
- HTTP endpoint for telemetry ingestion

## ⚛️ Frontend Components

### Pages (14)
- Login, Home/Dashboard
- Devices (list + detail), Assets
- Customers, Alarms
- Dashboards (list + editor)
- Rule Chains (list + editor)
- Users, Profile, Settings

### Redux Slices (9)
- auth, devices, assets, customers
- alarms, dashboards, ruleChains
- users, ui

### Shared Components (6)
- DataTable, ConfirmDialog, PageHeader
- LoadingOverlay, EmptyState, StatCard

### Widgets (5)
- TimeSeriesChart, GaugeWidget
- BarChartWidget, PieChartWidget
- AlarmWidget, DeviceStatusWidget

### Custom Hooks
- useAuth, useAppDispatch, useAppSelector
- useTelemetrySubscription, useAttributesSubscription
- useTelemetry, useLatestTelemetry

## 🚀 Quick Start

### Docker Compose (Recommended)
```bash
docker-compose up -d
```

### Development Mode
```bash
./start.sh dev
```

### Manual Setup
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend (in another terminal)
cd frontend
npm install
npm run dev
```

## 🔐 Default Credentials

| Role | Email | Password |
|------|-------|----------|
| System Admin | sysadmin@iot.local | admin123 |
| Tenant Admin | admin@demo.local | demo123 |
| Customer User | user@demo.local | user123 |

## 📡 Access URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| API Docs (ReDoc) | http://localhost:8000/redoc |
| MQTT Broker | localhost:1883 |
| MQTT WebSocket | localhost:9001 |

## 🔌 Device Connectivity

### HTTP Telemetry
```bash
curl -X POST http://localhost:8000/api/v1/devices/{token}/telemetry \
  -H "Content-Type: application/json" \
  -d '{"temperature": 25.5, "humidity": 60}'
```

### MQTT Telemetry
```bash
mosquitto_pub -h localhost -t "v1/devices/me/telemetry" \
  -u "{device_token}" \
  -m '{"temperature": 25.5}'
```

## 📄 License

MIT License
