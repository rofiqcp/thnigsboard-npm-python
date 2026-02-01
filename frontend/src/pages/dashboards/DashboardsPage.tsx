import React, { useEffect, useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  IconButton,
  Tooltip,
  Card,
  CardContent,
  CardMedia,
  Typography,
  Grid,
  Chip,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  OpenInNew as OpenIcon,
  Dashboard as DashboardIcon,
} from '@mui/icons-material';
import { PageHeader, ConfirmDialog } from '../../components/shared';
import { useAppDispatch, useAppSelector, useNotification } from '../../hooks';
import {
  fetchDashboards,
  createDashboard,
  updateDashboard,
  deleteDashboard,
} from '../../store/slices/dashboardsSlice';
import { Dashboard, DashboardCreate, DashboardUpdate } from '../../types';

const DashboardsPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { showSuccess, showError } = useNotification();

  const { items: dashboards, loading, totalElements } = useAppSelector(
    (state) => state.dashboards
  );

  const [searchText, setSearchText] = useState('');
  const [dialogOpen, setDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [editingDashboard, setEditingDashboard] = useState<Dashboard | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Dashboard | null>(null);
  const [formData, setFormData] = useState<DashboardCreate>({
    title: '',
  });

  useEffect(() => {
    dispatch(fetchDashboards({ page: 0, pageSize: 50 }));
  }, [dispatch]);

  const handleSearch = useCallback(
    (search: string) => {
      setSearchText(search);
      dispatch(fetchDashboards({ page: 0, pageSize: 50, textSearch: search }));
    },
    [dispatch]
  );

  const handleRefresh = useCallback(() => {
    dispatch(fetchDashboards({ page: 0, pageSize: 50, textSearch: searchText }));
  }, [dispatch, searchText]);

  const handleOpenDialog = (dashboard?: Dashboard) => {
    if (dashboard) {
      setEditingDashboard(dashboard);
      setFormData({ title: dashboard.title });
    } else {
      setEditingDashboard(null);
      setFormData({ title: '' });
    }
    setDialogOpen(true);
  };

  const handleSave = async () => {
    try {
      if (editingDashboard) {
        await dispatch(
          updateDashboard({ id: editingDashboard.id, dashboard: formData as DashboardUpdate })
        ).unwrap();
        showSuccess('Dashboard updated successfully');
      } else {
        await dispatch(createDashboard(formData)).unwrap();
        showSuccess('Dashboard created successfully');
      }
      setDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to save dashboard');
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    try {
      await dispatch(deleteDashboard(deleteTarget.id)).unwrap();
      showSuccess('Dashboard deleted successfully');
      setDeleteDialogOpen(false);
      setDeleteTarget(null);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to delete dashboard');
    }
  };

  const filteredDashboards = searchText
    ? dashboards.filter((d: Dashboard) =>
        d.title.toLowerCase().includes(searchText.toLowerCase())
      )
    : dashboards;

  return (
    <Box>
      <PageHeader
        title="Dashboards"
        subtitle="View and manage your dashboards"
        breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Dashboards' }]}
        action={{
          label: 'Add Dashboard',
          icon: <AddIcon />,
          onClick: () => handleOpenDialog(),
        }}
      />

      {/* Search */}
      <Box sx={{ mb: 3 }}>
        <TextField
          size="small"
          placeholder="Search dashboards..."
          value={searchText}
          onChange={(e) => handleSearch(e.target.value)}
          sx={{ minWidth: 300 }}
        />
      </Box>

      {/* Dashboard Grid */}
      <Grid container spacing={3}>
        {filteredDashboards.map((dashboard: Dashboard) => (
          <Grid item xs={12} sm={6} md={4} lg={3} key={dashboard.id}>
            <Card
              sx={{
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
                cursor: 'pointer',
                transition: 'transform 0.2s, box-shadow 0.2s',
                '&:hover': {
                  transform: 'translateY(-4px)',
                  boxShadow: 4,
                },
              }}
              onClick={() => navigate(`/dashboards/${dashboard.id}`)}
            >
              <Box
                sx={{
                  height: 140,
                  bgcolor: 'primary.light',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <DashboardIcon sx={{ fontSize: 64, color: 'primary.contrastText', opacity: 0.7 }} />
              </Box>
              <CardContent sx={{ flexGrow: 1 }}>
                <Typography variant="h6" noWrap gutterBottom>
                  {dashboard.title}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {dashboard.configuration?.widgets?.length || 0} widget(s)
                </Typography>
                <Typography variant="caption" color="text.secondary" display="block">
                  Created: {new Date(dashboard.created_at).toLocaleDateString()}
                </Typography>
              </CardContent>
              <Box sx={{ p: 1, display: 'flex', justifyContent: 'flex-end', gap: 0.5 }}>
                <Tooltip title="Open Dashboard">
                  <IconButton
                    size="small"
                    onClick={(e) => {
                      e.stopPropagation();
                      navigate(`/dashboards/${dashboard.id}`);
                    }}
                  >
                    <OpenIcon fontSize="small" />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Edit">
                  <IconButton
                    size="small"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleOpenDialog(dashboard);
                    }}
                  >
                    <EditIcon fontSize="small" />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Delete">
                  <IconButton
                    size="small"
                    color="error"
                    onClick={(e) => {
                      e.stopPropagation();
                      setDeleteTarget(dashboard);
                      setDeleteDialogOpen(true);
                    }}
                  >
                    <DeleteIcon fontSize="small" />
                  </IconButton>
                </Tooltip>
              </Box>
            </Card>
          </Grid>
        ))}

        {filteredDashboards.length === 0 && !loading && (
          <Grid item xs={12}>
            <Box sx={{ textAlign: 'center', py: 6 }}>
              <DashboardIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
              <Typography variant="h6" color="text.secondary">
                No dashboards found
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Create a new dashboard to get started
              </Typography>
              <Button
                variant="contained"
                startIcon={<AddIcon />}
                onClick={() => handleOpenDialog()}
                sx={{ mt: 2 }}
              >
                Create Dashboard
              </Button>
            </Box>
          </Grid>
        )}
      </Grid>

      {/* Create/Edit Dialog */}
      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>{editingDashboard ? 'Edit Dashboard' : 'Create Dashboard'}</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Dashboard Title"
            fullWidth
            value={formData.title}
            onChange={(e) => setFormData({ ...formData, title: e.target.value })}
            required
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleSave} variant="contained" disabled={!formData.title}>
            {editingDashboard ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>

      <ConfirmDialog
        open={deleteDialogOpen}
        title="Delete Dashboard"
        message={`Are you sure you want to delete "${deleteTarget?.title}"?`}
        confirmText="Delete"
        confirmColor="error"
        type="warning"
        onConfirm={handleDelete}
        onCancel={() => {
          setDeleteDialogOpen(false);
          setDeleteTarget(null);
        }}
      />
    </Box>
  );
};

export default DashboardsPage;
