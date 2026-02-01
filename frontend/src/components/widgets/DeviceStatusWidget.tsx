import React from 'react';
import {
  Card,
  CardContent,
  CardHeader,
  Box,
  Typography,
  Avatar,
  Chip,
  List,
  ListItem,
  ListItemAvatar,
  ListItemText,
  LinearProgress,
} from '@mui/material';
import {
  Memory as DeviceIcon,
  SignalWifi4Bar as OnlineIcon,
  SignalWifiOff as OfflineIcon,
} from '@mui/icons-material';
import { Device } from '../../types';

interface DeviceStatusWidgetProps {
  title?: string;
  devices: Device[];
  maxItems?: number;
  onViewDevice?: (device: Device) => void;
}

const DeviceStatusWidget: React.FC<DeviceStatusWidgetProps> = ({
  title = 'Device Status',
  devices,
  maxItems = 6,
  onViewDevice,
}) => {
  // Group devices by status (assuming additional_info contains status)
  const onlineDevices = devices.filter(
    (d) => d.additional_info?.active !== false
  );
  const offlineDevices = devices.filter(
    (d) => d.additional_info?.active === false
  );

  const totalDevices = devices.length;
  const onlineCount = onlineDevices.length;
  const offlineCount = offlineDevices.length;
  const onlinePercentage = totalDevices > 0 ? (onlineCount / totalDevices) * 100 : 0;

  const displayedDevices = devices.slice(0, maxItems);

  return (
    <Card>
      <CardHeader title={title} />
      <CardContent>
        {/* Summary */}
        <Box sx={{ mb: 3 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
            <Typography variant="body2" color="text.secondary">
              Online: {onlineCount}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Offline: {offlineCount}
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={onlinePercentage}
            sx={{
              height: 8,
              borderRadius: 4,
              bgcolor: 'error.light',
              '& .MuiLinearProgress-bar': {
                bgcolor: 'success.main',
                borderRadius: 4,
              },
            }}
          />
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5, textAlign: 'center' }}>
            {onlinePercentage.toFixed(1)}% Online
          </Typography>
        </Box>

        {/* Device List */}
        <List dense>
          {displayedDevices.map((device) => {
            const isOnline = device.additional_info?.active !== false;
            return (
              <ListItem
                key={device.id}
                sx={{
                  borderRadius: 1,
                  mb: 0.5,
                  cursor: onViewDevice ? 'pointer' : 'default',
                  '&:hover': { bgcolor: 'action.hover' },
                }}
                onClick={() => onViewDevice?.(device)}
              >
                <ListItemAvatar>
                  <Avatar
                    sx={{
                      bgcolor: isOnline ? 'success.light' : 'error.light',
                      width: 36,
                      height: 36,
                    }}
                  >
                    <DeviceIcon fontSize="small" />
                  </Avatar>
                </ListItemAvatar>
                <ListItemText
                  primary={
                    <Typography variant="body2" noWrap>
                      {device.name}
                    </Typography>
                  }
                  secondary={device.device_type}
                />
                <Chip
                  icon={isOnline ? <OnlineIcon /> : <OfflineIcon />}
                  label={isOnline ? 'Online' : 'Offline'}
                  size="small"
                  color={isOnline ? 'success' : 'error'}
                  variant="outlined"
                  sx={{ minWidth: 90 }}
                />
              </ListItem>
            );
          })}
        </List>
      </CardContent>
    </Card>
  );
};

export default DeviceStatusWidget;
