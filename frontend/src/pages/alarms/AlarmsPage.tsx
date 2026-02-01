import React, { useEffect, useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Chip,
  IconButton,
  Tooltip,
  ToggleButtonGroup,
  ToggleButton,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import {
  CheckCircle as AckIcon,
  Clear as ClearIcon,
  Visibility as ViewIcon,
} from '@mui/icons-material';
import { PageHeader, DataTable, Column, ConfirmDialog } from '../../components/shared';
import { useAppDispatch, useAppSelector, useNotification } from '../../hooks';
import { fetchAlarms, acknowledgeAlarm, clearAlarm } from '../../store/slices/alarmsSlice';
import { Alarm, AlarmSeverity, AlarmStatus } from '../../types';

const AlarmsPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { showSuccess, showError } = useNotification();

  const { items: alarms, loading, totalElements, currentPage, pageSize } = useAppSelector(
    (state) => state.alarms
  );

  const [statusFilter, setStatusFilter] = useState<'all' | 'active' | 'cleared'>('active');
  const [severityFilter, setSeverityFilter] = useState<AlarmSeverity | 'all'>('all');
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [actionDialogOpen, setActionDialogOpen] = useState(false);
  const [actionType, setActionType] = useState<'acknowledge' | 'clear'>('acknowledge');

  useEffect(() => {
    loadAlarms();
  }, [statusFilter, severityFilter]);

  const loadAlarms = useCallback(() => {
    const statusList: AlarmStatus[] | undefined =
      statusFilter === 'active'
        ? ['ACTIVE_UNACK', 'ACTIVE_ACK']
        : statusFilter === 'cleared'
        ? ['CLEARED_UNACK', 'CLEARED_ACK']
        : undefined;

    const severityList = severityFilter !== 'all' ? [severityFilter] : undefined;

    dispatch(fetchAlarms({ page: 0, pageSize: 20, statusList, severityList }));
  }, [dispatch, statusFilter, severityFilter, pageSize]);

  const handlePageChange = useCallback(
    (page: number) => {
      const statusList: AlarmStatus[] | undefined =
        statusFilter === 'active'
          ? ['ACTIVE_UNACK', 'ACTIVE_ACK']
          : statusFilter === 'cleared'
          ? ['CLEARED_UNACK', 'CLEARED_ACK']
          : undefined;

      dispatch(fetchAlarms({ page, pageSize, statusList }));
    },
    [dispatch, pageSize, statusFilter]
  );

  const handleAcknowledge = async (alarmId?: string) => {
    const ids = alarmId ? [alarmId] : selectedIds;
    try {
      for (const id of ids) {
        await dispatch(acknowledgeAlarm(id)).unwrap();
      }
      showSuccess(`${ids.length} alarm(s) acknowledged`);
      setSelectedIds([]);
      loadAlarms();
    } catch (error: any) {
      showError(error.message || 'Failed to acknowledge alarm');
    }
  };

  const handleClear = async (alarmId?: string) => {
    const ids = alarmId ? [alarmId] : selectedIds;
    try {
      for (const id of ids) {
        await dispatch(clearAlarm(id)).unwrap();
      }
      showSuccess(`${ids.length} alarm(s) cleared`);
      setSelectedIds([]);
      loadAlarms();
    } catch (error: any) {
      showError(error.message || 'Failed to clear alarm');
    }
  };

  const getSeverityColor = (severity: AlarmSeverity) => {
    switch (severity) {
      case 'CRITICAL':
        return 'error';
      case 'MAJOR':
        return 'error';
      case 'MINOR':
        return 'warning';
      case 'WARNING':
        return 'warning';
      default:
        return 'info';
    }
  };

  const getStatusLabel = (status: AlarmStatus) => {
    switch (status) {
      case 'ACTIVE_UNACK':
        return 'Active (Unack)';
      case 'ACTIVE_ACK':
        return 'Active (Ack)';
      case 'CLEARED_UNACK':
        return 'Cleared (Unack)';
      case 'CLEARED_ACK':
        return 'Resolved';
      default:
        return status;
    }
  };

  const columns: Column<Alarm>[] = [
    { id: 'alarm_type', label: 'Type', minWidth: 150 },
    {
      id: 'severity',
      label: 'Severity',
      minWidth: 100,
      format: (value: AlarmSeverity) => (
        <Chip
          label={value}
          size="small"
          color={getSeverityColor(value) as any}
          variant="filled"
        />
      ),
    },
    {
      id: 'status',
      label: 'Status',
      minWidth: 120,
      format: (value: AlarmStatus) => (
        <Chip
          label={getStatusLabel(value)}
          size="small"
          variant="outlined"
          color={value.startsWith('ACTIVE') ? 'error' : 'success'}
        />
      ),
    },
    { id: 'originator_type', label: 'Entity Type', minWidth: 100 },
    {
      id: 'start_time',
      label: 'Start Time',
      minWidth: 150,
      format: (value: string) => new Date(value).toLocaleString(),
    },
    {
      id: 'end_time',
      label: 'End Time',
      minWidth: 150,
      format: (value: string) => (value ? new Date(value).toLocaleString() : '-'),
    },
    {
      id: 'actions',
      label: 'Actions',
      minWidth: 140,
      align: 'center',
      sortable: false,
      format: (_, row: Alarm) => (
        <Box sx={{ display: 'flex', justifyContent: 'center', gap: 0.5 }}>
          <Tooltip title="View">
            <IconButton size="small" onClick={() => navigate(`/alarms/${row.id}`)}>
              <ViewIcon fontSize="small" />
            </IconButton>
          </Tooltip>
          {row.status === 'ACTIVE_UNACK' && (
            <Tooltip title="Acknowledge">
              <IconButton
                size="small"
                color="primary"
                onClick={(e) => {
                  e.stopPropagation();
                  handleAcknowledge(row.id);
                }}
              >
                <AckIcon fontSize="small" />
              </IconButton>
            </Tooltip>
          )}
          {(row.status === 'ACTIVE_UNACK' || row.status === 'ACTIVE_ACK') && (
            <Tooltip title="Clear">
              <IconButton
                size="small"
                color="success"
                onClick={(e) => {
                  e.stopPropagation();
                  handleClear(row.id);
                }}
              >
                <ClearIcon fontSize="small" />
              </IconButton>
            </Tooltip>
          )}
        </Box>
      ),
    },
  ];

  return (
    <Box>
      <PageHeader
        title="Alarms"
        subtitle="Monitor and manage system alarms"
        breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Alarms' }]}
      >
        <ToggleButtonGroup
          value={statusFilter}
          exclusive
          onChange={(_, value) => value && setStatusFilter(value)}
          size="small"
          sx={{ mr: 2 }}
        >
          <ToggleButton value="all">All</ToggleButton>
          <ToggleButton value="active">Active</ToggleButton>
          <ToggleButton value="cleared">Cleared</ToggleButton>
        </ToggleButtonGroup>

        <FormControl size="small" sx={{ minWidth: 120 }}>
          <InputLabel>Severity</InputLabel>
          <Select
            value={severityFilter}
            label="Severity"
            onChange={(e) => setSeverityFilter(e.target.value as any)}
          >
            <MenuItem value="all">All</MenuItem>
            <MenuItem value="CRITICAL">Critical</MenuItem>
            <MenuItem value="MAJOR">Major</MenuItem>
            <MenuItem value="MINOR">Minor</MenuItem>
            <MenuItem value="WARNING">Warning</MenuItem>
          </Select>
        </FormControl>
      </PageHeader>

      <DataTable
        columns={columns}
        data={alarms}
        totalElements={totalElements}
        page={currentPage}
        pageSize={pageSize}
        loading={loading}
        selectable
        selectedIds={selectedIds}
        onSelectionChange={setSelectedIds}
        onPageChange={handlePageChange}
        onRefresh={loadAlarms}
        onRowClick={(row) => navigate(`/alarms/${row.id}`)}
        emptyMessage="No alarms found"
        actions={
          selectedIds.length > 0 && (
            <Box sx={{ display: 'flex', gap: 1 }}>
              <Tooltip title="Acknowledge selected">
                <IconButton color="primary" onClick={() => handleAcknowledge()}>
                  <AckIcon />
                </IconButton>
              </Tooltip>
              <Tooltip title="Clear selected">
                <IconButton color="success" onClick={() => handleClear()}>
                  <ClearIcon />
                </IconButton>
              </Tooltip>
            </Box>
          )
        }
      />
    </Box>
  );
};

export default AlarmsPage;
