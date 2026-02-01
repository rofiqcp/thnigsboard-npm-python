# IoT Platform

Open-source IoT platform for data collection, processing, visualization, and device management.

Built with Python (FastAPI) backend and React (npm) frontend.

## 🚀 Features

- **Device Management**: Provision, monitor and control your IoT devices
- **Data Collection**: Collect and store telemetry data in scalable way
- **Visualization**: Create real-time dashboards with custom widgets
- **Rule Engine**: Define data processing rules and automate workflows
- **Alarms**: Threshold monitoring and alarm notifications
- **Multi-tenancy**: Support for multiple tenants and customers
- **MQTT/HTTP Transport**: Multiple protocol support for device connectivity

## 📁 Project Structure

```
iot/
├── backend/                    # Python FastAPI Backend
│   ├── app/
│   │   ├── api/               # REST API endpoints
│   │   ├── core/              # Core configurations
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic
│   │   ├── rule_engine/       # Rule engine implementation
│   │   ├── transport/         # MQTT/HTTP transport
│   │   └── main.py            # Application entry point
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # React Frontend (npm)
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   ├── store/             # Redux store
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🛠️ Tech Stack

### Backend
- **Python 3.11+**
- **FastAPI** - Modern web framework
- **SQLAlchemy** - ORM for database
- **PostgreSQL** - Primary database
- **Redis** - Caching & message broker
- **Paho MQTT** - MQTT client/broker
- **Celery** - Task queue for rule engine
- **JWT** - Authentication

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Material UI** - Component library
- **Redux Toolkit** - State management
- **React Router** - Navigation
- **Axios** - HTTP client
- **ECharts** - Data visualization

## 🚀 Quick Start

### Using Docker Compose

```bash
docker-compose up -d
```

### Manual Setup

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📚 API Documentation

Once running, access API docs at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 📄 License

Apache 2.0 License
