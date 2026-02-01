import React, { useState, useEffect, useCallback } from 'react';
import { useParams } from 'react-router-dom';
import {
  Box,
  Paper,
  Grid,
  IconButton,
  Button,
  Menu,
  MenuItem,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  Typography,
  Fab,
  Tooltip,
  Divider,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Save as SaveIcon,
  MoreVert as MoreVertIcon,
  Fullscreen as FullscreenIcon,
  Settings as SettingsIcon,
  Delete as DeleteIcon,
} from '@mui/icons-material';
import { PageHeader } from '../../components/shared';
import { TimeSeriesChart, GaugeWidget, AlarmWidget } from '../../components/widgets';
import { dashboardService } from '../../services/api';
import { Dashboard, DashboardWidget, WidgetType } from '../../types';

interface WidgetConfig {
  type: WidgetType;
  title: string;
  settings: Record<string, any>;
  dataSource?: {
    entityId: string;
    entityType: string;
    keys: string[];
  };
}

const DashboardEditor: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [widgets, setWidgets] = useState<DashboardWidget[]>([]);
  const [isEditing, setIsEditing] = useState(false);
  const [widgetDialogOpen, setWidgetDialogOpen] = useState(false);
  const [selectedWidget, setSelectedWidget] = useState<DashboardWidget | null>(null);
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  
  const [widgetForm, setWidgetForm] = useState<WidgetConfig>({
    type: 'timeseries',
    title: '',
    settings: {},
  });

  const fetchDashboard = useCallback(async () => {
    if (!id) return;
    try {
      const data = await dashboardService.getById(id);
      setDashboard(data);
      // In a real app, widgets would be part of dashboard.configuration
      setWidgets([
        {
          id: '1',
          type: 'timeseries',
          title: 'Temperature',
          row: 0,
          col: 0,
          sizeX: 6,
          sizeY: 3,
          config: { keys: ['temperature'] },
        },
        {
          id: '2',
          type: 'gauge',
          title: 'Humidity',
          row: 0,
          col: 6,
          sizeX: 3,
          sizeY: 3,
          config: { min: 0, max: 100, unit: '%' },
        },
        {
          id: '3',
          type: 'alarm',
          title: 'Recent Alarms',
          row: 3,
          col: 0,
          sizeX: 6,
          sizeY: 3,
          config: { maxItems: 5 },
        },
      ]);
    } catch (error) {
      console.error('Failed to fetch dashboard:', error);
    }
  }, [id]);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  const handleAddWidget = () => {
    setSelectedWidget(null);
    setWidgetForm({
      type: 'timeseries',
      title: '',
      settings: {},
    });
    setWidgetDialogOpen(true);
  };

  const handleEditWidget = (widget: DashboardWidget) => {
    setSelectedWidget(widget);
    setWidgetForm({
      type: widget.type,
      title: widget.title,
      settings: widget.config || {},
    });
    setWidgetDialogOpen(true);
    setAnchorEl(null);
  };

  const handleDeleteWidget = (widgetId: string) => {
    setWidgets(widgets.filter(w => w.id !== widgetId));
    setAnchorEl(null);
  };

  const handleSaveWidget = () => {
    if (selectedWidget) {
      // Update existing widget
      setWidgets(widgets.map(w => 
        w.id === selectedWidget.id 
          ? { ...w, title: widgetForm.title, type: widgetForm.type, config: widgetForm.settings }
          : w
      ));
    } else {
      // Add new widget
      const newWidget: DashboardWidget = {
        id: Date.now().toString(),
        type: widgetForm.type,
        title: widgetForm.title,
        row: Math.max(...widgets.map(w => w.row + w.sizeY), 0),
        col: 0,
        sizeX: 6,
        sizeY: 3,
        config: widgetForm.settings,
      };
      setWidgets([...widgets, newWidget]);
    }
    setWidgetDialogOpen(false);
  };

  const handleSaveDashboard = async () => {
    if (!dashboard) return;
    try {
      await dashboardService.update(dashboard.id, {
        ...dashboard,
        configuration: { widgets },
      });
      setIsEditing(false);
    } catch (error) {
      console.error('Failed to save dashboard:', error);
    }
  };

  const renderWidget = (widget: DashboardWidget) => {
    const content = () => {
      switch (widget.type) {
        case 'timeseries':
          return (
            <TimeSeriesChart
              data={[
                { timestamp: Date.now() - 60000, temperature: 25 },
                { timestamp: Date.now() - 50000, temperature: 26 },
                { timestamp: Date.now() - 40000, temperature: 24 },
                { timestamp: Date.now() - 30000, temperature: 27 },
                { timestamp: Date.now() - 20000, temperature: 25 },
                { timestamp: Date.now() - 10000, temperature: 26 },
                { timestamp: Date.now(), temperature: 25 },
              ]}
              keys={widget.config?.keys || ['temperature']}
            />
          );
        case 'gauge':
          return (
            <GaugeWidget
              value={65}
              min={widget.config?.min || 0}
              max={widget.config?.max || 100}
              unit={widget.config?.unit || ''}
              title={widget.title}
            />
          );
        case 'alarm':
          return (
            <AlarmWidget
              alarms={[
                { id: '1', type: 'HIGH_TEMPERATURE', severity: 'CRITICAL', status: 'ACTIVE_UNACK', createdTime: Date.now() - 30000 } as any,
                { id: '2', type: 'LOW_BATTERY', severity: 'WARNING', status: 'ACTIVE_ACK', createdTime: Date.now() - 60000 } as any,
              ]}
              maxItems={widget.config?.maxItems || 5}
            />
          );
        default:
          return <Typography>Unknown widget type</Typography>;
      }
    };

    return (
      <Grid item xs={12} md={widget.sizeX} key={widget.id}>
        <Paper sx={{ p: 2, height: widget.sizeY * 100, position: 'relative' }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
            <Typography variant="subtitle1">{widget.title}</Typography>
            {isEditing && (
              <IconButton
                size="small"
                onClick={(e) => {
                  setSelectedWidget(widget);
                  setAnchorEl(e.currentTarget);
                }}
              >
                <MoreVertIcon />
              </IconButton>
            )}
          </Box>
          <Divider sx={{ mb: 1 }} />
          <Box sx={{ height: 'calc(100% - 48px)' }}>
            {content()}
          </Box>
        </Paper>
      </Grid>
    );
  };

  return (
    <Box>
      <PageHeader
        title={dashboard?.title || 'Dashboard'}
        breadcrumbs={[
          { label: 'Home', path: '/' },
          { label: 'Dashboards', path: '/dashboards' },
          { label: dashboard?.title || 'Loading...' },
        ]}
        action={
          isEditing ? (
            <Button
              variant="contained"
              startIcon={<SaveIcon />}
              onClick={handleSaveDashboard}
            >
              Save
            </Button>
          ) : (
            <Button
              variant="outlined"
              startIcon={<EditIcon />}
              onClick={() => setIsEditing(true)}
            >
              Edit
            </Button>
          )
        }
      />

      <Grid container spacing={2}>
        {widgets.map(renderWidget)}
      </Grid>

      {isEditing && (
        <Tooltip title="Add Widget">
          <Fab
            color="primary"
            sx={{ position: 'fixed', bottom: 24, right: 24 }}
            onClick={handleAddWidget}
          >
            <AddIcon />
          </Fab>
        </Tooltip>
      )}

      {/* Widget Menu */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={() => setAnchorEl(null)}
      >
        <MenuItem onClick={() => selectedWidget && handleEditWidget(selectedWidget)}>
          <SettingsIcon sx={{ mr: 1 }} /> Configure
        </MenuItem>
        <MenuItem onClick={() => selectedWidget && handleDeleteWidget(selectedWidget.id)}>
          <DeleteIcon sx={{ mr: 1 }} /> Delete
        </MenuItem>
      </Menu>

      {/* Widget Dialog */}
      <Dialog 
        open={widgetDialogOpen} 
        onClose={() => setWidgetDialogOpen(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>
          {selectedWidget ? 'Edit Widget' : 'Add Widget'}
        </DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            label="Title"
            value={widgetForm.title}
            onChange={(e) => setWidgetForm({ ...widgetForm, title: e.target.value })}
            margin="normal"
          />
          <FormControl fullWidth margin="normal">
            <InputLabel>Widget Type</InputLabel>
            <Select
              value={widgetForm.type}
              label="Widget Type"
              onChange={(e) => setWidgetForm({ ...widgetForm, type: e.target.value as WidgetType })}
            >
              <MenuItem value="timeseries">Time Series Chart</MenuItem>
              <MenuItem value="gauge">Gauge</MenuItem>
              <MenuItem value="bar">Bar Chart</MenuItem>
              <MenuItem value="pie">Pie Chart</MenuItem>
              <MenuItem value="table">Table</MenuItem>
              <MenuItem value="alarm">Alarms</MenuItem>
              <MenuItem value="map">Map</MenuItem>
            </Select>
          </FormControl>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setWidgetDialogOpen(false)}>Cancel</Button>
          <Button 
            onClick={handleSaveWidget} 
            variant="contained"
            disabled={!widgetForm.title}
          >
            {selectedWidget ? 'Update' : 'Add'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default DashboardEditor;
