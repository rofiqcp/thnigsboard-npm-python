import React from 'react';
import { Box, Typography } from '@mui/material';
import { PageHeader } from '../../components/shared';

const CustomerDetails: React.FC = () => {
  return (
    <Box>
      <PageHeader
        title="Customer Details"
        breadcrumbs={[
          { label: 'Home', path: '/' },
          { label: 'Customers', path: '/customers' },
          { label: 'Details' },
        ]}
      />
      <Typography>Customer details page - coming soon</Typography>
    </Box>
  );
};

export default CustomerDetails;
