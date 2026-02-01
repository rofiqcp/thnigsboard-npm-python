# IoT Platform Backend

FastAPI-based backend for the IoT Platform, inspired by ThingsBoard.

## Features

- 🔐 JWT Authentication with refresh tokens
- 📊 Multi-tenant architecture
- 🔔 Real-time alarm management
- 📈 Time-series telemetry storage (TimescaleDB)
- 🔗 Rule engine for data processing
- 📱 Multi-protocol device support (MQTT, HTTP, CoAP)
- 🔄 WebSocket for real-time updates
- ⚙️ Async processing with Celery

## Tech Stack

- **FastAPI** - High-performance async web framework
- **SQLAlchemy 2.0** - Async ORM
- **PostgreSQL** - Primary database
- **TimescaleDB** - Time-series extension
- **Redis** - Caching and Celery broker
- **Celery** - Background task processing
- **Paho-MQTT** - MQTT client
- **Pydantic v2** - Data validation

## Project Structure

```
app/
├── api/
│   └── v1/
│       ├── endpoints/
│       │   ├── auth.py           # Authentication
│       │   ├── devices.py        # Device CRUD
│       │   ├── assets.py         # Asset CRUD
│       │   ├── customers.py      # Customer CRUD
│       │   ├── users.py          # User CRUD
│       │   ├── alarms.py         # Alarm management
│       │   ├── dashboards.py     # Dashboard CRUD
│       │   ├── rule_chains.py    # Rule chain CRUD
│       │   ├── telemetry.py      # Telemetry API
│       │   └── websocket.py      # WebSocket handlers
│       └── router.py
├── core/
│   ├── config.py                 # Configuration
│   ├── security.py               # JWT & password utils
│   └── database.py               # Database setup
├── models/
│   ├── base.py                   # Base model
│   ├── user.py                   # User model
│   ├── device.py                 # Device model
│   ├── asset.py                  # Asset model
│   ├── customer.py               # Customer model
│   ├── alarm.py                  # Alarm model
│   ├── dashboard.py              # Dashboard model
│   ├── rule_chain.py             # Rule chain model
│   ├── telemetry.py              # Telemetry model
│   ├── attribute.py              # Attribute model
│   ├── relation.py               # Entity relation model
│   └── audit_log.py              # Audit log model
├── schemas/
│   ├── user.py                   # User schemas
│   ├── device.py                 # Device schemas
│   ├── asset.py                  # Asset schemas
│   ├── customer.py               # Customer schemas
│   ├── alarm.py                  # Alarm schemas
│   ├── dashboard.py              # Dashboard schemas
│   ├── rule_chain.py             # Rule chain schemas
│   ├── telemetry.py              # Telemetry schemas
│   └── common.py                 # Common schemas
├── services/
│   ├── user_service.py           # User business logic
│   ├── device_service.py         # Device business logic
│   ├── asset_service.py          # Asset business logic
│   ├── customer_service.py       # Customer business logic
│   ├── alarm_service.py          # Alarm business logic
│   ├── dashboard_service.py      # Dashboard business logic
│   ├── rule_chain_service.py     # Rule chain business logic
│   ├── telemetry_service.py      # Telemetry business logic
│   └── attribute_service.py      # Attribute business logic
├── rule_engine/
│   ├── engine.py                 # Rule engine core
│   ├── nodes/                    # Rule nodes
│   │   ├── filter.py             # Filter nodes
│   │   ├── transform.py          # Transformation nodes
│   │   └── action.py             # Action nodes
│   └── message.py                # Rule message
├── transport/
│   ├── mqtt/
│   │   ├── client.py             # MQTT client
│   │   └── handler.py            # MQTT message handler
│   └── http/
│       └── handler.py            # HTTP transport handler
├── tasks/
│   ├── celery_app.py             # Celery configuration
│   ├── device_tasks.py           # Device-related tasks
│   ├── alarm_tasks.py            # Alarm-related tasks
│   ├── rule_engine_tasks.py      # Rule engine tasks
│   └── cleanup_tasks.py          # Cleanup tasks
└── main.py                       # Application entry
```

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 14+ with TimescaleDB
- Redis 7+
- MQTT Broker (Mosquitto recommended)

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env with your configuration
```

### Environment Variables

Key environment variables (see `.env.example` for full list):

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/iot_platform

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
JWT_SECRET_KEY=your-secret-key
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# MQTT
MQTT_BROKER_HOST=localhost
MQTT_BROKER_PORT=1883
```

### Database Setup

```bash
# Create database
createdb iot_platform

# Enable TimescaleDB
psql -d iot_platform -c "CREATE EXTENSION IF NOT EXISTS timescaledb;"

# Run migrations
alembic upgrade head

# Seed initial data
python scripts/seed_data.py
```

### Running

```bash
# Start FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Start Celery worker (separate terminal)
celery -A app.tasks.celery_app worker --loglevel=info

# Start Celery beat (separate terminal)
celery -A app.tasks.celery_app beat --loglevel=info
```

### Docker

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f backend
```

## API Documentation

Once running, access the API documentation at:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## Authentication

The API uses JWT tokens:

```bash
# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "sysadmin@iot.local", "password": "admin123"}'

# Use token
curl http://localhost:8000/api/v1/devices \
  -H "Authorization: Bearer <access_token>"
```

## Telemetry Protocols

### HTTP

```bash
# Post telemetry
curl -X POST http://localhost:8000/api/v1/devices/{token}/telemetry \
  -H "Content-Type: application/json" \
  -d '{"temperature": 25.5, "humidity": 60}'
```

### MQTT

```bash
# Connect to broker
mosquitto_pub -h localhost -t "v1/devices/me/telemetry" \
  -u "<device_token>" \
  -m '{"temperature": 25.5}'
```

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Specific test file
pytest tests/test_devices.py -v
```

## License

MIT
