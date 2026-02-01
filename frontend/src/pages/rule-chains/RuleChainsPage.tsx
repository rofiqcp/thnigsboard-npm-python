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
  Chip,
  FormControlLabel,
  Switch,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  Visibility as ViewIcon,
  Star as StarIcon,
  StarBorder as StarBorderIcon,
} from '@mui/icons-material';
import { PageHeader, DataTable, Column, ConfirmDialog } from '../../components/shared';
import { useAppDispatch, useAppSelector, useNotification } from '../../hooks';
import {
  fetchRuleChains,
  createRuleChain,
  updateRuleChain,
  deleteRuleChain,
  setRootRuleChain,
} from '../../store/slices/ruleChainsSlice';
import { RuleChain, RuleChainCreate, RuleChainUpdate } from '../../types';

const RuleChainsPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { showSuccess, showError } = useNotification();

  const { items: ruleChains, loading, totalElements, currentPage, pageSize } = useAppSelector(
    (state) => state.ruleChains
  );

  const [searchText, setSearchText] = useState('');
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [editingRuleChain, setEditingRuleChain] = useState<RuleChain | null>(null);
  const [formData, setFormData] = useState<RuleChainCreate>({
    name: '',
    is_debug_mode: false,
  });

  useEffect(() => {
    dispatch(fetchRuleChains({ page: 0, pageSize: 20 }));
  }, [dispatch]);

  const handleSearch = useCallback(
    (search: string) => {
      setSearchText(search);
      dispatch(fetchRuleChains({ page: 0, pageSize, textSearch: search }));
    },
    [dispatch, pageSize]
  );

  const handlePageChange = useCallback(
    (page: number) => {
      dispatch(fetchRuleChains({ page, pageSize, textSearch: searchText }));
    },
    [dispatch, pageSize, searchText]
  );

  const handleRefresh = useCallback(() => {
    dispatch(fetchRuleChains({ page: currentPage, pageSize, textSearch: searchText }));
  }, [dispatch, currentPage, pageSize, searchText]);

  const handleOpenDialog = (ruleChain?: RuleChain) => {
    if (ruleChain) {
      setEditingRuleChain(ruleChain);
      setFormData({
        name: ruleChain.name,
        is_debug_mode: ruleChain.is_debug_mode,
      });
    } else {
      setEditingRuleChain(null);
      setFormData({ name: '', is_debug_mode: false });
    }
    setDialogOpen(true);
  };

  const handleSave = async () => {
    try {
      if (editingRuleChain) {
        await dispatch(
          updateRuleChain({ id: editingRuleChain.id, ruleChain: formData as RuleChainUpdate })
        ).unwrap();
        showSuccess('Rule chain updated successfully');
      } else {
        await dispatch(createRuleChain(formData)).unwrap();
        showSuccess('Rule chain created successfully');
      }
      setDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to save rule chain');
    }
  };

  const handleDelete = async () => {
    try {
      for (const id of selectedIds) {
        await dispatch(deleteRuleChain(id)).unwrap();
      }
      showSuccess(`${selectedIds.length} rule chain(s) deleted`);
      setSelectedIds([]);
      setDeleteDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to delete rule chains');
    }
  };

  const handleSetRoot = async (ruleChain: RuleChain) => {
    if (ruleChain.is_root) return;
    try {
      await dispatch(setRootRuleChain(ruleChain.id)).unwrap();
      showSuccess(`"${ruleChain.name}" is now the root rule chain`);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to set root rule chain');
    }
  };

  const columns: Column<RuleChain>[] = [
    {
      id: 'name',
      label: 'Name',
      minWidth: 200,
      format: (value: string, row: RuleChain) => (
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          {value}
          {row.is_root && (
            <Chip label="Root" size="small" color="primary" variant="outlined" />
          )}
        </Box>
      ),
    },
    {
      id: 'is_debug_mode',
      label: 'Debug',
      minWidth: 80,
      align: 'center',
      format: (value: boolean) => (
        <Chip
          label={value ? 'On' : 'Off'}
          size="small"
          color={value ? 'warning' : 'default'}
          variant="outlined"
        />
      ),
    },
    {
      id: 'nodes',
      label: 'Nodes',
      minWidth: 80,
      align: 'center',
      format: (value: any[]) => value?.length || 0,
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
      minWidth: 140,
      align: 'center',
      sortable: false,
      format: (_, row: RuleChain) => (
        <Box sx={{ display: 'flex', justifyContent: 'center', gap: 0.5 }}>
          <Tooltip title={row.is_root ? 'Root Rule Chain' : 'Set as Root'}>
            <IconButton
              size="small"
              color={row.is_root ? 'primary' : 'default'}
              onClick={(e) => {
                e.stopPropagation();
                handleSetRoot(row);
              }}
            >
              {row.is_root ? <StarIcon fontSize="small" /> : <StarBorderIcon fontSize="small" />}
            </IconButton>
          </Tooltip>
          <Tooltip title="View">
            <IconButton size="small" onClick={() => navigate(`/rule-chains/${row.id}`)}>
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
              disabled={row.is_root}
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
        title="Rule Chains"
        subtitle="Configure your data processing rules"
        breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Rule Chains' }]}
        action={{
          label: 'Add Rule Chain',
          icon: <AddIcon />,
          onClick: () => handleOpenDialog(),
        }}
      />

      <DataTable
        columns={columns}
        data={ruleChains}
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
        onRowClick={(row) => navigate(`/rule-chains/${row.id}`)}
        onDelete={(ids) => {
          setSelectedIds(ids);
          setDeleteDialogOpen(true);
        }}
        searchPlaceholder="Search rule chains..."
        emptyMessage="No rule chains found"
      />

      {/* Create/Edit Dialog */}
      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>{editingRuleChain ? 'Edit Rule Chain' : 'Create Rule Chain'}</DialogTitle>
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
          <FormControlLabel
            control={
              <Switch
                checked={formData.is_debug_mode}
                onChange={(e) => setFormData({ ...formData, is_debug_mode: e.target.checked })}
              />
            }
            label="Debug Mode"
            sx={{ mt: 1 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleSave} variant="contained" disabled={!formData.name}>
            {editingRuleChain ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>

      <ConfirmDialog
        open={deleteDialogOpen}
        title="Delete Rule Chain(s)"
        message={`Are you sure you want to delete ${selectedIds.length} rule chain(s)?`}
        confirmText="Delete"
        confirmColor="error"
        type="warning"
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialogOpen(false)}
      />
    </Box>
  );
};

export default RuleChainsPage;
