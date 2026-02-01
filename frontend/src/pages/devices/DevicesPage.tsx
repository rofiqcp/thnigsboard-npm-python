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
  FormControlLabel,
  Switch,
  Chip,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  Visibility as ViewIcon,
} from '@mui/icons-material';
import { PageHeader, DataTable, Column, ConfirmDialog } from '../../components/shared';
import { useAppDispatch, useAppSelector, useNotification } from '../../hooks';
import {
  fetchDevices,
  createDevice,
  updateDevice,
  deleteDevice,
} from '../../store/slices/devicesSlice';
import { Device, DeviceCreate, DeviceUpdate } from '../../types';

const DevicesPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { showSuccess, showError } = useNotification();

  const { items: devices, loading, totalElements, currentPage, pageSize } = useAppSelector(
    (state) => state.devices
  );

  const [searchText, setSearchText] = useState('');
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [editingDevice, setEditingDevice] = useState<Device | null>(null);
  const [formData, setFormData] = useState<DeviceCreate>({
    name: '',
    device_type: '',
    label: '',
    is_gateway: false,
  });

  useEffect(() => {
    dispatch(fetchDevices({ page: 0, pageSize: 20 }));
  }, [dispatch]);

  const handleSearch = useCallback(
    (search: string) => {
      setSearchText(search);
      dispatch(fetchDevices({ page: 0, pageSize, textSearch: search }));
    },
    [dispatch, pageSize]
  );

  const handlePageChange = useCallback(
    (page: number) => {
      dispatch(fetchDevices({ page, pageSize, textSearch: searchText }));
    },
    [dispatch, pageSize, searchText]
  );

  const handlePageSizeChange = useCallback(
    (newPageSize: number) => {
      dispatch(fetchDevices({ page: 0, pageSize: newPageSize, textSearch: searchText }));
    },
    [dispatch, searchText]
  );

  const handleRefresh = useCallback(() => {
    dispatch(fetchDevices({ page: currentPage, pageSize, textSearch: searchText }));
  }, [dispatch, currentPage, pageSize, searchText]);

  const handleOpenDialog = (device?: Device) => {
    if (device) {
      setEditingDevice(device);
      setFormData({
        name: device.name,
        device_type: device.device_type,
        label: device.label || '',
        is_gateway: device.is_gateway,
      });
    } else {
      setEditingDevice(null);
      setFormData({
        name: '',
        device_type: '',
        label: '',
        is_gateway: false,
      });
    }
    setDialogOpen(true);
  };

  const handleCloseDialog = () => {
    setDialogOpen(false);
    setEditingDevice(null);
  };

  const handleSave = async () => {
    try {
      if (editingDevice) {
        await dispatch(
          updateDevice({ id: editingDevice.id, device: formData as DeviceUpdate })
        ).unwrap();
        showSuccess('Device updated successfully');
      } else {
        await dispatch(createDevice(formData)).unwrap();
        showSuccess('Device created successfully');
      }
      handleCloseDialog();
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to save device');
    }
  };

  const handleDelete = async () => {
    try {
      for (const id of selectedIds) {
        await dispatch(deleteDevice(id)).unwrap();
      }
      showSuccess(`${selectedIds.length} device(s) deleted successfully`);
      setSelectedIds([]);
      setDeleteDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to delete devices');
    }
  };

  const columns: Column<Device>[] = [
    {
      id: 'name',
      label: 'Name',
      minWidth: 150,
    },
    {
      id: 'device_type',
      label: 'Type',
      minWidth: 120,
    },
    {
      id: 'label',
      label: 'Label',
      minWidth: 120,
    },
    {
      id: 'is_gateway',
      label: 'Gateway',
      minWidth: 80,
      align: 'center',
      format: (value: boolean) => (
        <Chip
          label={value ? 'Yes' : 'No'}
          size="small"
          color={value ? 'primary' : 'default'}
          variant="outlined"
        />
      ),
    },
    {
      id: 'created_at',
      label: 'Created',
      minWidth: 150,
      format: (value: string) => new Date(value).toLocaleDateString(),
    },
    {
      id: 'actions',
      label: 'Actions',
      minWidth: 120,
      align: 'center',
      sortable: false,
      format: (_, row: Device) => (
        <Box sx={{ display: 'flex', justifyContent: 'center', gap: 0.5 }}>
          <Tooltip title="View">
            <IconButton size="small" onClick={() => navigate(`/devices/${row.id}`)}>
              <ViewIcon fontSize="small" />
            </IconButton>
          </Tooltip>
          <Tooltip title="Edit">
            <IconButton
              size="small"
              onClick={(e) => {
                e.stopPropagation();
                handleOpenDialog(row);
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
                setSelectedIds([row.id]);
                setDeleteDialogOpen(true);
              }}
            >
              <DeleteIcon fontSize="small" />
            </IconButton>
          </Tooltip>
        </Box>
      ),
    },
  ];

  return (
    <Box>
      <PageHeader
        title="Devices"
        subtitle="Manage your IoT devices"
        breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Devices' }]}
        action={{
          label: 'Add Device',
          icon: <AddIcon />,
          onClick: () => handleOpenDialog(),
        }}
      />

      <DataTable
        columns={columns}
        data={devices}
        totalElements={totalElements}
        page={currentPage}
        pageSize={pageSize}
        loading={loading}
        selectable
        selectedIds={selectedIds}
        onSelectionChange={setSelectedIds}
        onPageChange={handlePageChange}
        onPageSizeChange={handlePageSizeChange}
        onSearch={handleSearch}
        onRefresh={handleRefresh}
        onRowClick={(row) => navigate(`/devices/${row.id}`)}
        onDelete={(ids) => {
          setSelectedIds(ids);
          setDeleteDialogOpen(true);
        }}
        searchPlaceholder="Search devices..."
        emptyMessage="No devices found"
      />

      {/* Create/Edit Dialog */}
      <Dialog open={dialogOpen} onClose={handleCloseDialog} maxWidth="sm" fullWidth>
        <DialogTitle>{editingDevice ? 'Edit Device' : 'Add Device'}</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Name"
            fullWidth
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            required
          />
          <TextField
            margin="dense"
            label="Device Type"
            fullWidth
            value={formData.device_type}
            onChange={(e) => setFormData({ ...formData, device_type: e.target.value })}
            required
          />
          <TextField
            margin="dense"
            label="Label"
            fullWidth
            value={formData.label}
            onChange={(e) => setFormData({ ...formData, label: e.target.value })}
          />
          <FormControlLabel
            control={
              <Switch
                checked={formData.is_gateway}
                onChange={(e) => setFormData({ ...formData, is_gateway: e.target.checked })}
              />
            }
            label="Is Gateway"
            sx={{ mt: 1 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Cancel</Button>
          <Button onClick={handleSave} variant="contained" disabled={!formData.name || !formData.device_type}>
            {editingDevice ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Delete Confirmation Dialog */}
      <ConfirmDialog
        open={deleteDialogOpen}
        title="Delete Device(s)"
        message={`Are you sure you want to delete ${selectedIds.length} device(s)? This action cannot be undone.`}
        confirmText="Delete"
        confirmColor="error"
        type="warning"
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialogOpen(false)}
      />
    </Box>
  );
};

export default DevicesPage;
