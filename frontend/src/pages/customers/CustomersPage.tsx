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
  fetchCustomers,
  createCustomer,
  updateCustomer,
  deleteCustomer,
} from '../../store/slices/customersSlice';
import { Customer, CustomerCreate, CustomerUpdate } from '../../types';

const CustomersPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { showSuccess, showError } = useNotification();

  const { items: customers, loading, totalElements, currentPage, pageSize } = useAppSelector(
    (state) => state.customers
  );

  const [searchText, setSearchText] = useState('');
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [editingCustomer, setEditingCustomer] = useState<Customer | null>(null);
  const [formData, setFormData] = useState<CustomerCreate>({
    title: '',
    country: '',
    city: '',
    address: '',
    phone: '',
    email: '',
  });

  useEffect(() => {
    dispatch(fetchCustomers({ page: 0, pageSize: 20 }));
  }, [dispatch]);

  const handleSearch = useCallback(
    (search: string) => {
      setSearchText(search);
      dispatch(fetchCustomers({ page: 0, pageSize, textSearch: search }));
    },
    [dispatch, pageSize]
  );

  const handlePageChange = useCallback(
    (page: number) => {
      dispatch(fetchCustomers({ page, pageSize, textSearch: searchText }));
    },
    [dispatch, pageSize, searchText]
  );

  const handleRefresh = useCallback(() => {
    dispatch(fetchCustomers({ page: currentPage, pageSize, textSearch: searchText }));
  }, [dispatch, currentPage, pageSize, searchText]);

  const handleOpenDialog = (customer?: Customer) => {
    if (customer) {
      setEditingCustomer(customer);
      setFormData({
        title: customer.title,
        country: customer.country || '',
        city: customer.city || '',
        address: customer.address || '',
        phone: customer.phone || '',
        email: customer.email || '',
      });
    } else {
      setEditingCustomer(null);
      setFormData({ title: '', country: '', city: '', address: '', phone: '', email: '' });
    }
    setDialogOpen(true);
  };

  const handleSave = async () => {
    try {
      if (editingCustomer) {
        await dispatch(
          updateCustomer({ id: editingCustomer.id, customer: formData as CustomerUpdate })
        ).unwrap();
        showSuccess('Customer updated successfully');
      } else {
        await dispatch(createCustomer(formData)).unwrap();
        showSuccess('Customer created successfully');
      }
      setDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to save customer');
    }
  };

  const handleDelete = async () => {
    try {
      for (const id of selectedIds) {
        await dispatch(deleteCustomer(id)).unwrap();
      }
      showSuccess(`${selectedIds.length} customer(s) deleted`);
      setSelectedIds([]);
      setDeleteDialogOpen(false);
      handleRefresh();
    } catch (error: any) {
      showError(error.message || 'Failed to delete customers');
    }
  };

  const columns: Column<Customer>[] = [
    { id: 'title', label: 'Title', minWidth: 150 },
    { id: 'email', label: 'Email', minWidth: 180 },
    { id: 'phone', label: 'Phone', minWidth: 120 },
    { id: 'city', label: 'City', minWidth: 100 },
    { id: 'country', label: 'Country', minWidth: 100 },
    {
      id: 'created_at',
      label: 'Created',
      minWidth: 120,
      format: (value: string) => new Date(value).toLocaleDateString(),
    },
    {
      id: 'actions',
      label: 'Actions',
      minWidth: 120,
      align: 'center',
      sortable: false,
      format: (_, row: Customer) => (
        <Box sx={{ display: 'flex', justifyContent: 'center', gap: 0.5 }}>
          <Tooltip title="View">
            <IconButton size="small" onClick={() => navigate(`/customers/${row.id}`)}>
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
        title="Customers"
        subtitle="Manage your customers"
        breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Customers' }]}
        action={{
          label: 'Add Customer',
          icon: <AddIcon />,
          onClick: () => handleOpenDialog(),
        }}
      />

      <DataTable
        columns={columns}
        data={customers}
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
        onRowClick={(row) => navigate(`/customers/${row.id}`)}
        onDelete={(ids) => {
          setSelectedIds(ids);
          setDeleteDialogOpen(true);
        }}
        searchPlaceholder="Search customers..."
        emptyMessage="No customers found"
      />

      {/* Create/Edit Dialog */}
      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>{editingCustomer ? 'Edit Customer' : 'Add Customer'}</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Title"
            fullWidth
            value={formData.title}
            onChange={(e) => setFormData({ ...formData, title: e.target.value })}
            required
          />
          <TextField
            margin="dense"
            label="Email"
            type="email"
            fullWidth
            value={formData.email}
            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
          />
          <TextField
            margin="dense"
            label="Phone"
            fullWidth
            value={formData.phone}
            onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
          />
          <TextField
            margin="dense"
            label="Address"
            fullWidth
            value={formData.address}
            onChange={(e) => setFormData({ ...formData, address: e.target.value })}
          />
          <TextField
            margin="dense"
            label="City"
            fullWidth
            value={formData.city}
            onChange={(e) => setFormData({ ...formData, city: e.target.value })}
          />
          <TextField
            margin="dense"
            label="Country"
            fullWidth
            value={formData.country}
            onChange={(e) => setFormData({ ...formData, country: e.target.value })}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleSave} variant="contained" disabled={!formData.title}>
            {editingCustomer ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>

      <ConfirmDialog
        open={deleteDialogOpen}
        title="Delete Customer(s)"
        message={`Are you sure you want to delete ${selectedIds.length} customer(s)?`}
        confirmText="Delete"
        confirmColor="error"
        type="warning"
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialogOpen(false)}
      />
    </Box>
  );
};

export default CustomersPage;
