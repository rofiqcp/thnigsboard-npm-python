# IoT Platform Frontend

React-based frontend for the IoT Platform, inspired by ThingsBoard.

## Features

- 📊 Real-time dashboard with customizable widgets
- 📱 Device management and monitoring
- 🔔 Alarm management with severity levels
- 👥 Customer and user management
- 🔗 Rule chain configuration (visual editor)
- 📈 Time-series data visualization
- 🌙 Light/Dark theme support
- 📱 Responsive design

## Tech Stack

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Redux Toolkit** - State management
- **React Router v6** - Routing
- **Material-UI (MUI) v5** - Component library
- **Recharts** - Charts and visualizations
- **Axios** - HTTP client
- **WebSocket** - Real-time communication
- **MQTT.js** - MQTT client for device communication

## Project Structure

```
src/
├── components/
│   ├── shared/         # Reusable UI components
│   │   ├── DataTable.tsx
│   │   ├── ConfirmDialog.tsx
│   │   ├── PageHeader.tsx
│   │   ├── LoadingOverlay.tsx
│   │   ├── EmptyState.tsx
│   │   └── StatCard.tsx
│   └── widgets/        # Dashboard widgets
│       ├── TimeSeriesChart.tsx
│       ├── GaugeWidget.tsx
│       ├── ChartWidgets.tsx
│       ├── AlarmWidget.tsx
│       └── DeviceStatusWidget.tsx
├── hooks/
│   ├── index.ts        # Custom hooks (useAuth, useAppDispatch, etc.)
│   ├── useWebSocket.ts # WebSocket subscription hooks
│   └── useTelemetry.ts # Telemetry data hooks
├── layouts/
│   ├── AuthLayout.tsx  # Auth pages wrapper
│   └── MainLayout.tsx  # Main app layout with sidebar
├── pages/
│   ├── auth/           # Login, Register
│   ├── home/           # Dashboard home
│   ├── devices/        # Device management
│   ├── assets/         # Asset management
│   ├── customers/      # Customer management
│   ├── alarms/         # Alarm management
│   ├── dashboards/     # Custom dashboards
│   ├── rule-chains/    # Rule chain editor
│   ├── users/          # User management
│   ├── profile/        # User profile
│   └── settings/       # System settings
├── services/
│   ├── api.ts          # API service modules
│   ├── websocket.ts    # WebSocket service
│   └── mqtt.ts         # MQTT client service
├── store/
│   ├── index.ts        # Redux store configuration
│   └── slices/         # Redux slices
├── theme/
│   └── index.ts        # MUI theme configuration
├── types/
│   └── index.ts        # TypeScript interfaces
├── utils/
│   ├── constants.ts    # App constants
│   ├── helpers.ts      # Utility functions
│   └── validators.ts   # Form validation
├── App.tsx             # Main app with routing
└── index.tsx           # Entry point
```

## Getting Started

### Prerequisites

- Node.js 18+
- npm or yarn
- Backend API running (default: http://localhost:8000)

### Installation

```bash
# Install dependencies
npm install

# Copy environment file
cp .env.example .env.local

# Start development server
npm run dev
```

### Environment Variables

Create a `.env.local` file:

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/api/v1/ws
VITE_MQTT_URL=ws://localhost:9001
```

### Available Scripts

```bash
npm run dev      # Start development server
npm run build    # Build for production
npm run preview  # Preview production build
npm run lint     # Run ESLint
npm run format   # Format code with Prettier
npm run test     # Run tests
```

## Pages Overview

### Dashboard (Home)
- Overview statistics (devices, alarms, etc.)
- Recent alarms list
- Device status summary
- Time-series charts for key metrics

### Devices
- List all devices with search/filter
- Device details with telemetry tabs
- Real-time attribute updates
- Device credentials management

### Assets
- Hierarchical asset management
- Asset-device relationships
- Asset telemetry

### Customers
- Multi-tenant customer management
- Customer-user assignments
- Customer-specific dashboards

### Alarms
- Active alarm monitoring
- Acknowledge/Clear alarms
- Alarm history
- Severity-based filtering

### Dashboards
- Create custom dashboards
- Drag-and-drop widget layout
- Multiple widget types support
- Public/private dashboards

### Rule Chains
- Visual rule chain editor
- Node-based programming
- Debug mode for testing
- Pre-built node library

## API Integration

The frontend communicates with the backend through:

1. **REST API** - CRUD operations
2. **WebSocket** - Real-time updates (telemetry, alarms)
3. **MQTT** - Device communication (via broker)

## Contributing

1. Follow the existing code structure
2. Use TypeScript for all new files
3. Add tests for new features
4. Use MUI components where possible
5. Follow the existing naming conventions

## License

MIT
