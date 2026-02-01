import React from 'react';
import {
  Card,
  CardContent,
  CardHeader,
  Box,
  Typography,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Chip,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Circle as CircleIcon,
  CheckCircle as CheckCircleIcon,
  Warning as WarningIcon,
  Error as ErrorIcon,
  Info as InfoIcon,
  Visibility as VisibilityIcon,
} from '@mui/icons-material';
import { Alarm, AlarmSeverity, AlarmStatus } from '../../types';

interface AlarmWidgetProps {
  title?: string;
  alarms: Alarm[];
  maxItems?: number;
  onViewAlarm?: (alarm: Alarm) => void;
  onViewAll?: () => void;
}

const AlarmWidget: React.FC<AlarmWidgetProps> = ({
  title = 'Recent Alarms',
  alarms,
  maxItems = 5,
  onViewAlarm,
  onViewAll,
}) => {
  const getSeverityIcon = (severity: AlarmSeverity) => {
    switch (severity) {
      case 'CRITICAL':
        return <ErrorIcon sx={{ color: 'error.main' }} />;
      case 'MAJOR':
        return <WarningIcon sx={{ color: 'error.light' }} />;
      case 'MINOR':
        return <WarningIcon sx={{ color: 'warning.main' }} />;
      case 'WARNING':
        return <InfoIcon sx={{ color: 'warning.light' }} />;
      default:
        return <CircleIcon sx={{ color: 'info.main' }} />;
    }
  };

  const getSeverityColor = (severity: AlarmSeverity): 'error' | 'warning' | 'info' | 'default' => {
    switch (severity) {
      case 'CRITICAL':
      case 'MAJOR':
        return 'error';
      case 'MINOR':
      case 'WARNING':
        return 'warning';
      default:
        return 'info';
    }
  };

  const getStatusLabel = (status: AlarmStatus): string => {
    switch (status) {
      case 'ACTIVE_UNACK':
        return 'Active';
      case 'ACTIVE_ACK':
        return 'Acknowledged';
      case 'CLEARED_UNACK':
        return 'Cleared';
      case 'CLEARED_ACK':
        return 'Resolved';
      default:
        return status;
    }
  };

  const displayedAlarms = alarms.slice(0, maxItems);

  return (
    <Card>
      <CardHeader
        title={title}
        action={
          onViewAll && (
            <Chip
              label="View All"
              size="small"
              onClick={onViewAll}
              sx={{ cursor: 'pointer' }}
            />
          )
        }
      />
      <CardContent sx={{ pt: 0 }}>
        {displayedAlarms.length === 0 ? (
          <Box sx={{ py: 4, textAlign: 'center' }}>
            <CheckCircleIcon sx={{ fontSize: 48, color: 'success.main', mb: 1 }} />
            <Typography variant="body1" color="text.secondary">
              No active alarms
            </Typography>
          </Box>
        ) : (
          <List dense>
            {displayedAlarms.map((alarm) => (
              <ListItem
                key={alarm.id}
                secondaryAction={
                  onViewAlarm && (
                    <Tooltip title="View details">
                      <IconButton size="small" onClick={() => onViewAlarm(alarm)}>
                        <VisibilityIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                  )
                }
                sx={{
                  borderRadius: 1,
                  mb: 0.5,
                  bgcolor: 'background.default',
                  '&:hover': { bgcolor: 'action.hover' },
                }}
              >
                <ListItemIcon sx={{ minWidth: 36 }}>
                  {getSeverityIcon(alarm.severity)}
                </ListItemIcon>
                <ListItemText
                  primary={
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Typography variant="body2" noWrap sx={{ maxWidth: 200 }}>
                        {alarm.alarm_type}
                      </Typography>
                      <Chip
                        label={alarm.severity}
                        size="small"
                        color={getSeverityColor(alarm.severity)}
                        sx={{ fontSize: '0.7rem', height: 20 }}
                      />
                    </Box>
                  }
                  secondary={
                    <Typography variant="caption" color="text.secondary">
                      {getStatusLabel(alarm.status)} •{' '}
                      {new Date(alarm.start_time).toLocaleString()}
                    </Typography>
                  }
                />
              </ListItem>
            ))}
          </List>
        )}
      </CardContent>
    </Card>
  );
};

export default AlarmWidget;
