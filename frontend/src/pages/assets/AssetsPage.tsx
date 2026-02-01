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
  fetchAssets,
  createAsset,
  updateAsset,
  deleteAsset,
} from '../../store/slices/assetsSlice';
import { Asset, AssetCreate, AssetUpdate } from '../../types';

const AssetsPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { showSuccess, showError } = useNotification();

  const { items: assets, loading, totalElements, currentPage, pageSize } = useAppSelector(
    (state) => state.assets
  );

  const [searchText, setSearchText] = useState('');
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [editingAsset, setEditingAsset] = useState<Asset | null>(null);
  const [formData, setFormData] = useState<AssetCreate>({
    name: '',
    asset_type: '',
    label: '',
  });

  useEffect(() => {
    dispatch(fetchAssets({ page: 0, pageSize: 20 }));
  }, [dispatch]);

  const handleSearch = useCallback(
    (search: string) => {
      setSearchText(search);
      dispatch(fetchAssets({ page: 0, pageSize, textSearch: search }));
    },
    [dispatch, pageSize]
  );

  const handlePageChange = useCallback(
    (page: number) => {
      dispatch(fetchAssets({ page, pageSize, textSearch: searchText }));
    },
    [dispatch, pageSize, searchText]
  );

  const handleRefresh = useCallback(() => {
    dispatch(fetchAssets({ page: currentPage, pageSize, textSearch: searchText }));
  }, [dispatch, currentPage, pageSize, searchText]);

  const handleOpenDialog = (asset?: Asset) => {
    if (asset) {
      setEditingAsset(asset);
      setFormData({
        name: asset.name,
        asset_type: asset.asset_type,
        label: asset.label || '',
      });
    } else {
      setEditingAsset(null);
      setFormData({ name: '', asset_type: '', label: '' });
    }
    setDialogOpen(true);
  };

  const handleSave = async () => {
    try {
      if (editingAsset) {
        await dispatch(
          updateAsset({ id: editingAsset.id, asset: formData as AssetUpdate })
        ).unwrap();
        showSuccess('Asset updated successfully');
      } else {
        await dispatch(createAsset(formData)).unwrap();
        showSuccess('Asset created successfully');
      }
      setDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to save asset');
    }
  };

  const handleDelete = async () => {
    try {
      for (const id of selectedIds) {
        await dispatch(deleteAsset(id)).unwrap();
      }
      showSuccess(`${selectedIds.length} asset(s) deleted`);
      setSelectedIds([]);
      setDeleteDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to delete assets');
    }
  };

  const columns: Column<Asset>[] = [
    { id: 'name', label: 'Name', minWidth: 150 },
    { id: 'asset_type', label: 'Type', minWidth: 120 },
    { id: 'label', label: 'Label', minWidth: 120 },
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
      format: (_, row: Asset) => (
        <Box sx={{ display: 'flex', justifyContent: 'center', gap: 0.5 }}>
          <Tooltip title="View">
            <IconButton size="small" onClick={() => navigate(`/assets/${row.id}`)}>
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
        title="Assets"
        subtitle="Manage your assets and asset groups"
        breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Assets' }]}
        action={{
          label: 'Add Asset',
          icon: <AddIcon />,
          onClick: () => handleOpenDialog(),
        }}
      />

      <DataTable
        columns={columns}
        data={assets}
        totalElements={totalElements}
        page={currentPage}
        pageSize={pageSize}
        loading={loading}
        selectable
        selectedIds={selectedIds}
        onSelectionChange={setSelectedIds}
        onPageChange={handlePageChange}
        onSearch={handleSearch}
        onRefresh={handleRefresh}
        onRowClick={(row) => navigate(`/assets/${row.id}`)}
        onDelete={(ids) => {
          setSelectedIds(ids);
          setDeleteDialogOpen(true);
        }}
        searchPlaceholder="Search assets..."
        emptyMessage="No assets found"
      />

      {/* Create/Edit Dialog */}
      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>{editingAsset ? 'Edit Asset' : 'Add Asset'}</DialogTitle>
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
            label="Asset Type"
            fullWidth
            value={formData.asset_type}
            onChange={(e) => setFormData({ ...formData, asset_type: e.target.value })}
            required
          />
          <TextField
            margin="dense"
            label="Label"
            fullWidth
            value={formData.label}
            onChange={(e) => setFormData({ ...formData, label: e.target.value })}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button
            onClick={handleSave}
            variant="contained"
            disabled={!formData.name || !formData.asset_type}
          >
            {editingAsset ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>

      <ConfirmDialog
        open={deleteDialogOpen}
        title="Delete Asset(s)"
        message={`Are you sure you want to delete ${selectedIds.length} asset(s)?`}
        confirmText="Delete"
        confirmColor="error"
        type="warning"
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialogOpen(false)}
      />
    </Box>
  );
};

export default AssetsPage;
