import React, { useEffect, useState, useCallback } from 'react';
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
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
} from '@mui/icons-material';
import { PageHeader, DataTable, Column, ConfirmDialog } from '../../components/shared';
import { useAppDispatch, useAppSelector, useNotification, useAuth } from '../../hooks';
import {
  fetchUsers,
  createUser,
  updateUser,
  deleteUser,
} from '../../store/slices/usersSlice';
import { User, UserCreate, UserUpdate, Authority } from '../../types';

const UsersPage: React.FC = () => {
  const dispatch = useAppDispatch();
  const { showSuccess, showError } = useNotification();
  const { user: currentUser } = useAuth();

  const { items: users, loading, totalElements, currentPage, pageSize } = useAppSelector(
    (state) => state.users
  );

  const [searchText, setSearchText] = useState('');
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [editingUser, setEditingUser] = useState<User | null>(null);
  const [formData, setFormData] = useState<UserCreate>({
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    phone: '',
    authority: 'CUSTOMER_USER',
  });

  useEffect(() => {
    dispatch(fetchUsers({ page: 0, pageSize: 20 }));
  }, [dispatch]);

  const handleSearch = useCallback(
    (search: string) => {
      setSearchText(search);
      dispatch(fetchUsers({ page: 0, pageSize, textSearch: search }));
    },
    [dispatch, pageSize]
  );

  const handlePageChange = useCallback(
    (page: number) => {
      dispatch(fetchUsers({ page, pageSize, textSearch: searchText }));
    },
    [dispatch, pageSize, searchText]
  );

  const handleRefresh = useCallback(() => {
    dispatch(fetchUsers({ page: currentPage, pageSize, textSearch: searchText }));
  }, [dispatch, currentPage, pageSize, searchText]);

  const handleOpenDialog = (user?: User) => {
    if (user) {
      setEditingUser(user);
      setFormData({
        email: user.email,
        password: '',
        first_name: user.first_name || '',
        last_name: user.last_name || '',
        phone: user.phone || '',
        authority: user.authority,
      });
    } else {
      setEditingUser(null);
      setFormData({
        email: '',
        password: '',
        first_name: '',
        last_name: '',
        phone: '',
        authority: 'CUSTOMER_USER',
      });
    }
    setDialogOpen(true);
  };

  const handleSave = async () => {
    try {
      if (editingUser) {
        const updateData: UserUpdate = {
          first_name: formData.first_name,
          last_name: formData.last_name,
          phone: formData.phone,
        };
        await dispatch(updateUser({ id: editingUser.id, user: updateData })).unwrap();
        showSuccess('User updated successfully');
      } else {
        await dispatch(createUser(formData)).unwrap();
        showSuccess('User created successfully');
      }
      setDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to save user');
    }
  };

  const handleDelete = async () => {
    try {
      for (const id of selectedIds) {
        await dispatch(deleteUser(id)).unwrap();
      }
      showSuccess(`${selectedIds.length} user(s) deleted`);
      setSelectedIds([]);
      setDeleteDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to delete users');
    }
  };

  const getAuthorityLabel = (authority: Authority) => {
    switch (authority) {
      case 'SYS_ADMIN':
        return 'System Admin';
      case 'TENANT_ADMIN':
        return 'Tenant Admin';
      case 'CUSTOMER_USER':
        return 'Customer User';
      default:
        return authority;
    }
  };

  const getAuthorityColor = (authority: Authority): 'error' | 'warning' | 'info' => {
    switch (authority) {
      case 'SYS_ADMIN':
        return 'error';
      case 'TENANT_ADMIN':
        return 'warning';
      default:
        return 'info';
    }
  };

  const columns: Column<User>[] = [
    {
      id: 'email',
      label: 'Email',
      minWidth: 200,
    },
    {
      id: 'first_name',
      label: 'First Name',
      minWidth: 120,
      format: (value: string, row: User) =>
        `${row.first_name || ''} ${row.last_name || ''}`.trim() || '-',
    },
    {
      id: 'authority',
      label: 'Role',
      minWidth: 120,
      format: (value: Authority) => (
        <Chip
          label={getAuthorityLabel(value)}
          size="small"
          color={getAuthorityColor(value)}
          variant="outlined"
        />
      ),
    },
    {
      id: 'phone',
      label: 'Phone',
      minWidth: 120,
      format: (value: string) => value || '-',
    },
    {
      id: 'created_at',
      label: 'Created',
      minWidth: 120,
      format: (value: string) => new Date(value).toLocaleDateString(),
    },
    {
      id: 'actions',
      label: 'Actions',
      minWidth: 100,
      align: 'center',
      sortable: false,
      format: (_, row: User) => (
        <Box sx={{ display: 'flex', justifyContent: 'center', gap: 0.5 }}>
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
              disabled={row.id === currentUser?.id}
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
        title="Users"
        subtitle="Manage user accounts"
        breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Users' }]}
        action={{
          label: 'Add User',
          icon: <AddIcon />,
          onClick: () => handleOpenDialog(),
        }}
      />

      <DataTable
        columns={columns}
        data={users}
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
        onDelete={(ids) => {
          setSelectedIds(ids.filter((id) => id !== currentUser?.id));
          setDeleteDialogOpen(true);
        }}
        searchPlaceholder="Search users..."
        emptyMessage="No users found"
      />

      {/* Create/Edit Dialog */}
      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>{editingUser ? 'Edit User' : 'Create User'}</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Email"
            type="email"
            fullWidth
            value={formData.email}
            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
            required
            disabled={!!editingUser}
          />
          {!editingUser && (
            <TextField
              margin="dense"
              label="Password"
              type="password"
              fullWidth
              value={formData.password}
              onChange={(e) => setFormData({ ...formData, password: e.target.value })}
              required
            />
          )}
          <TextField
            margin="dense"
            label="First Name"
            fullWidth
            value={formData.first_name}
            onChange={(e) => setFormData({ ...formData, first_name: e.target.value })}
          />
          <TextField
            margin="dense"
            label="Last Name"
            fullWidth
            value={formData.last_name}
            onChange={(e) => setFormData({ ...formData, last_name: e.target.value })}
          />
          <TextField
            margin="dense"
            label="Phone"
            fullWidth
            value={formData.phone}
            onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
          />
          {!editingUser && currentUser?.authority === 'SYS_ADMIN' && (
            <FormControl fullWidth margin="dense">
              <InputLabel>Role</InputLabel>
              <Select
                value={formData.authority}
                label="Role"
                onChange={(e) =>
                  setFormData({ ...formData, authority: e.target.value as Authority })
                }
              >
                <MenuItem value="CUSTOMER_USER">Customer User</MenuItem>
                <MenuItem value="TENANT_ADMIN">Tenant Admin</MenuItem>
                <MenuItem value="SYS_ADMIN">System Admin</MenuItem>
              </Select>
            </FormControl>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button
            onClick={handleSave}
            variant="contained"
            disabled={!formData.email || (!editingUser && !formData.password)}
          >
            {editingUser ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>

      <ConfirmDialog
        open={deleteDialogOpen}
        title="Delete User(s)"
        message={`Are you sure you want to delete ${selectedIds.length} user(s)?`}
        confirmText="Delete"
        confirmColor="error"
        type="warning"
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialogOpen(false)}
      />
    </Box>
  );
};

export default UsersPage;
