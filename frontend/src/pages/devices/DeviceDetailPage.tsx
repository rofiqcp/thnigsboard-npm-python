import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Card,
  CardContent,
  Grid,
  Typography,
  Tabs,
  Tab,
  TextField,
  Button,
  Chip,
  Divider,
  List,
  ListItem,
  ListItemText,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Edit as EditIcon,
  Delete as DeleteIcon,
  ContentCopy as CopyIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';
import { PageHeader, ConfirmDialog, LoadingOverlay } from '../../components/shared';
import { TimeSeriesChart, GaugeWidget } from '../../components/widgets';
import { useAppDispatch, useAppSelector, useNotification } from '../../hooks';
import { useTelemetry, useAttributes } from '../../hooks/useTelemetry';
import { fetchDevice, deleteDevice } from '../../store/slices/devicesSlice';
import { deviceService } from '../../services/api';
import { DeviceCredentials } from '../../types';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

const TabPanel: React.FC<TabPanelProps> = ({ children, value, index }) => (
  <div hidden={value !== index} style={{ paddingTop: 16 }}>
    {value === index && children}
  </div>
);

const DeviceDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { showSuccess, showError } = useNotification();

  const { currentItem: device, loading } = useAppSelector((state) => state.devices);
  const [tabValue, setTabValue] = useState(0);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [credentials, setCredentials] = useState<DeviceCredentials | null>(null);

  // Telemetry hooks
  const { data: telemetryData, loading: telemetryLoading } = useTelemetry(
    'DEVICE',
    id || '',
    ['temperature', 'humidity', 'pressure'],
    { autoRefresh: true, refreshInterval: 5000 }
  );

  const { data: attributes, saveAttributes } = useAttributes('DEVICE', id || '');

  useEffect(() => {
    if (id) {
      dispatch(fetchDevice(id));
      loadCredentials();
    }
  }, [id, dispatch]);

  const loadCredentials = async () => {
    if (!id) return;
    try {
      const creds = await deviceService.getCredentials(id);
      setCredentials(creds);
    } catch (error) {
      // Credentials might not exist
    }
  };

  const handleDelete = async () => {
    if (!id) return;
    try {
      await dispatch(deleteDevice(id)).unwrap();
      showSuccess('Device deleted successfully');
      navigate('/devices');
    } catch (error: any) {
      showError(error.message || 'Failed to delete device');
    }
  };

  const handleCopyToken = () => {
    if (credentials?.credentials_id) {
      navigator.clipboard.writeText(credentials.credentials_id);
      showSuccess('Access token copied to clipboard');
    }
  };

  if (loading || !device) {
    return <LoadingOverlay loading={true} message="Loading device..." />;
  }

  return (
    <Box>
      <PageHeader
        title={device.name}
        subtitle={`${device.device_type} • ${device.is_gateway ? 'Gateway' : 'Device'}`}
        breadcrumbs={[
          { label: 'Home', path: '/' },
          { label: 'Devices', path: '/devices' },
          { label: device.name },
        ]}
      >
        <Button
          variant="outlined"
          startIcon={<EditIcon />}
          onClick={() => navigate(`/devices/${id}/edit`)}
          sx={{ mr: 1 }}
        >
          Edit
        </Button>
        <Button
          variant="outlined"
          color="error"
          startIcon={<DeleteIcon />}
          onClick={() => setDeleteDialogOpen(true)}
        >
          Delete
        </Button>
      </PageHeader>

      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="text.secondary">
                Device ID
              </Typography>
              <Typography variant="body1">{device.id}</Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="text.secondary">
                Type
              </Typography>
              <Typography variant="body1">{device.device_type}</Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="text.secondary">
                Label
              </Typography>
              <Typography variant="body1">{device.label || '-'}</Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="text.secondary">
                Status
              </Typography>
              <Chip
                label={device.additional_info?.active !== false ? 'Online' : 'Offline'}
                color={device.additional_info?.active !== false ? 'success' : 'error'}
                size="small"
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="text.secondary">
                Created
              </Typography>
              <Typography variant="body1">
                {new Date(device.created_at).toLocaleString()}
              </Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="text.secondary">
                Updated
              </Typography>
              <Typography variant="body1">
                {new Date(device.updated_at).toLocaleString()}
              </Typography>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Card>
        <Tabs value={tabValue} onChange={(_, v) => setTabValue(v)}>
          <Tab label="Telemetry" />
          <Tab label="Attributes" />
          <Tab label="Credentials" />
          <Tab label="Alarms" />
        </Tabs>

        <CardContent>
          {/* Telemetry Tab */}
          <TabPanel value={tabValue} index={0}>
            <Grid container spacing={3}>
              <Grid item xs={12}>
                <TimeSeriesChart
                  title="Telemetry Data"
                  data={telemetryData}
                  keys={['temperature', 'humidity', 'pressure']}
                  height={350}
                />
              </Grid>
              <Grid item xs={12} md={4}>
                <GaugeWidget
                  title="Temperature"
                  value={telemetryData.temperature?.[0]?.value || 0}
                  minValue={-20}
                  maxValue={60}
                  unit="°C"
                  thresholds={{ warning: 35, critical: 45 }}
                />
              </Grid>
              <Grid item xs={12} md={4}>
                <GaugeWidget
                  title="Humidity"
                  value={telemetryData.humidity?.[0]?.value || 0}
                  minValue={0}
                  maxValue={100}
                  unit="%"
                  thresholds={{ warning: 70, critical: 85 }}
                />
              </Grid>
              <Grid item xs={12} md={4}>
                <GaugeWidget
                  title="Pressure"
                  value={telemetryData.pressure?.[0]?.value || 0}
                  minValue={900}
                  maxValue={1100}
                  unit=" hPa"
                />
              </Grid>
            </Grid>
          </TabPanel>

          {/* Attributes Tab */}
          <TabPanel value={tabValue} index={1}>
            <List>
              {Object.entries(attributes).map(([key, value]) => (
                <ListItem key={key} divider>
                  <ListItemText
                    primary={key}
                    secondary={JSON.stringify(value)}
                  />
                </ListItem>
              ))}
              {Object.keys(attributes).length === 0 && (
                <Typography color="text.secondary" sx={{ py: 2, textAlign: 'center' }}>
                  No attributes found
                </Typography>
              )}
            </List>
          </TabPanel>

          {/* Credentials Tab */}
          <TabPanel value={tabValue} index={2}>
            {credentials ? (
              <Box>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  Access Token
                </Typography>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 3 }}>
                  <TextField
                    value={credentials.credentials_id}
                    fullWidth
                    InputProps={{ readOnly: true }}
                    size="small"
                  />
                  <Tooltip title="Copy to clipboard">
                    <IconButton onClick={handleCopyToken}>
                      <CopyIcon />
                    </IconButton>
                  </Tooltip>
                </Box>
                <Divider sx={{ my: 2 }} />
                <Typography variant="subtitle2" gutterBottom>
                  MQTT Connection
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Host: <code>mqtt://localhost:1883</code>
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Username: <code>{credentials.credentials_id}</code>
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Publish telemetry to: <code>v1/devices/me/telemetry</code>
                </Typography>
              </Box>
            ) : (
              <Typography color="text.secondary">
                No credentials available
              </Typography>
            )}
          </TabPanel>

          {/* Alarms Tab */}
          <TabPanel value={tabValue} index={3}>
            <Typography color="text.secondary" sx={{ textAlign: 'center', py: 2 }}>
              No alarms for this device
            </Typography>
          </TabPanel>
        </CardContent>
      </Card>

      <ConfirmDialog
        open={deleteDialogOpen}
        title="Delete Device"
        message={`Are you sure you want to delete "${device.name}"? This action cannot be undone.`}
        confirmText="Delete"
        confirmColor="error"
        type="warning"
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialogOpen(false)}
      />
    </Box>
  );
};

export default DeviceDetailPage;
