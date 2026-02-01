import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Grid, Box, Button } from '@mui/material';
import {
  Memory as DevicesIcon,
  Business as AssetsIcon,
  People as CustomersIcon,
  Warning as AlarmsIcon,
  TrendingUp as TrendingUpIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';
import { PageHeader, StatCard } from '../../components/shared';
import {
  TimeSeriesChart,
  AlarmWidget,
  DeviceStatusWidget,
  PieChartWidget,
} from '../../components/widgets';
import { useAppDispatch, useAppSelector } from '../../hooks';
import { fetchDevices } from '../../store/slices/devicesSlice';
import { fetchAssets } from '../../store/slices/assetsSlice';
import { fetchCustomers } from '../../store/slices/customersSlice';
import { fetchAlarms } from '../../store/slices/alarmsSlice';
import { Alarm, Device } from '../../types';

const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();

  const devices = useAppSelector((state) => state.devices.items);
  const assets = useAppSelector((state) => state.assets.items);
  const customers = useAppSelector((state) => state.customers.items);
  const alarms = useAppSelector((state) => state.alarms.items);
  const devicesTotal = useAppSelector((state) => state.devices.totalElements);
  const assetsTotal = useAppSelector((state) => state.assets.totalElements);
  const customersTotal = useAppSelector((state) => state.customers.totalElements);
  const alarmsTotal = useAppSelector((state) => state.alarms.totalElements);

  const [loading, setLoading] = useState(true);

  // Mock telemetry data for demo
  const [telemetryData, setTelemetryData] = useState<any>({
    temperature: [],
    humidity: [],
  });

  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      await Promise.all([
        dispatch(fetchDevices({ page: 0, pageSize: 10 })),
        dispatch(fetchAssets({ page: 0, pageSize: 10 })),
        dispatch(fetchCustomers({ page: 0, pageSize: 10 })),
        dispatch(fetchAlarms({ page: 0, pageSize: 10 })),
      ]);
      setLoading(false);

      // Generate mock telemetry data
      const now = Date.now();
      const mockData: any = {
        temperature: [],
        humidity: [],
      };

      for (let i = 30; i >= 0; i--) {
        const ts = now - i * 60000;
        mockData.temperature.push({
          ts,
          value: 20 + Math.random() * 10,
        });
        mockData.humidity.push({
          ts,
          value: 40 + Math.random() * 20,
        });
      }

      setTelemetryData(mockData);
    };

    loadData();
  }, [dispatch]);

  const handleRefresh = () => {
    dispatch(fetchDevices({ page: 0, pageSize: 10 }));
    dispatch(fetchAssets({ page: 0, pageSize: 10 }));
    dispatch(fetchCustomers({ page: 0, pageSize: 10 }));
    dispatch(fetchAlarms({ page: 0, pageSize: 10 }));
  };

  const activeAlarms = alarms.filter(
    (a: Alarm) => a.status === 'ACTIVE_UNACK' || a.status === 'ACTIVE_ACK'
  );

  const deviceTypeDistribution = devices.reduce((acc: any, device: Device) => {
    const type = device.device_type || 'Unknown';
    acc[type] = (acc[type] || 0) + 1;
    return acc;
  }, {});

  const pieData = Object.entries(deviceTypeDistribution).map(([name, value]) => ({
    name,
    value: value as number,
  }));

  return (
    <Box>
      <PageHeader
        title="Dashboard"
        subtitle="Overview of your IoT platform"
        action={{
          label: 'Refresh',
          icon: <RefreshIcon />,
          onClick: handleRefresh,
        }}
      />

      {/* Stats Grid */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Devices"
            value={devicesTotal}
            icon={<DevicesIcon />}
            color="#1976d2"
            loading={loading}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Assets"
            value={assetsTotal}
            icon={<AssetsIcon />}
            color="#2e7d32"
            loading={loading}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Customers"
            value={customersTotal}
            icon={<CustomersIcon />}
            color="#ed6c02"
            loading={loading}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Active Alarms"
            value={activeAlarms.length}
            icon={<AlarmsIcon />}
            color="#d32f2f"
            loading={loading}
          />
        </Grid>
      </Grid>

      {/* Charts Row */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={8}>
          <TimeSeriesChart
            title="Sensor Data"
            data={telemetryData}
            keys={['temperature', 'humidity']}
            height={300}
            yAxisLabel="Value"
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <PieChartWidget
            title="Device Types"
            data={pieData.length > 0 ? pieData : [{ name: 'No Data', value: 1 }]}
            height={300}
            innerRadius={40}
            outerRadius={80}
          />
        </Grid>
      </Grid>

      {/* Devices and Alarms Row */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <DeviceStatusWidget
            title="Device Status"
            devices={devices}
            maxItems={6}
            onViewDevice={(device) => navigate(`/devices/${device.id}`)}
          />
        </Grid>
        <Grid item xs={12} md={6}>
          <AlarmWidget
            title="Recent Alarms"
            alarms={alarms}
            maxItems={5}
            onViewAlarm={(alarm) => navigate(`/alarms/${alarm.id}`)}
            onViewAll={() => navigate('/alarms')}
          />
        </Grid>
      </Grid>
    </Box>
  );
};

export default HomePage;
