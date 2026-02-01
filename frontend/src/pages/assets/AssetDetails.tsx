import React from 'react';
import { Box, Typography } from '@mui/material';
import { PageHeader } from '../../components/shared';

const AssetDetails: React.FC = () => {
  return (
    <Box>
      <PageHeader
        title="Asset Details"
        breadcrumbs={[
          { label: 'Home', path: '/' },
          { label: 'Assets', path: '/assets' },
          { label: 'Details' },
        ]}
      />
      <Typography>Asset details page - coming soon</Typography>
    </Box>
  );
};

export default AssetDetails;
