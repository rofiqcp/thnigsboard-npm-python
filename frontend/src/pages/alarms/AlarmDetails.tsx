import React from 'react';
import { Box, Typography } from '@mui/material';
import { PageHeader } from '../../components/shared';

const AlarmDetails: React.FC = () => {
  return (
    <Box>
      <PageHeader
        title="Alarm Details"
        breadcrumbs={[
          { label: 'Home', path: '/' },
          { label: 'Alarms', path: '/alarms' },
          { label: 'Details' },
        ]}
      />
      <Typography>Alarm details page - coming soon</Typography>
    </Box>
  );
};

export default AlarmDetails;
