import React from 'react';
import { Box, Typography } from '@mui/material';
import { PageHeader } from '../../components/shared';

const UserDetails: React.FC = () => {
  return (
    <Box>
      <PageHeader
        title="User Details"
        breadcrumbs={[
          { label: 'Home', path: '/' },
          { label: 'Users', path: '/users' },
          { label: 'Details' },
        ]}
      />
      <Typography>User details page - coming soon</Typography>
    </Box>
  );
};

export default UserDetails;
