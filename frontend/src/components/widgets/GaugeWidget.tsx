import React from 'react';
import { Card, CardContent, CardHeader, Box, Typography, useTheme } from '@mui/material';
import { CircularProgressbar, buildStyles } from 'react-circular-progressbar';
import 'react-circular-progressbar/dist/styles.css';

interface GaugeWidgetProps {
  title: string;
  value: number;
  minValue?: number;
  maxValue?: number;
  unit?: string;
  thresholds?: {
    warning?: number;
    critical?: number;
  };
  size?: number;
}

const GaugeWidget: React.FC<GaugeWidgetProps> = ({
  title,
  value,
  minValue = 0,
  maxValue = 100,
  unit = '',
  thresholds,
  size = 150,
}) => {
  const theme = useTheme();

  const percentage = ((value - minValue) / (maxValue - minValue)) * 100;

  const getColor = () => {
    if (thresholds?.critical && value >= thresholds.critical) {
      return theme.palette.error.main;
    }
    if (thresholds?.warning && value >= thresholds.warning) {
      return theme.palette.warning.main;
    }
    return theme.palette.success.main;
  };

  const color = getColor();

  return (
    <Card>
      <CardHeader title={title} />
      <CardContent>
        <Box
          sx={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <Box sx={{ width: size, height: size }}>
            <CircularProgressbar
              value={percentage}
              text={`${value.toFixed(1)}${unit}`}
              styles={buildStyles({
                textSize: '16px',
                pathColor: color,
                textColor: theme.palette.text.primary,
                trailColor: theme.palette.divider,
              })}
            />
          </Box>
          <Box sx={{ mt: 2, display: 'flex', gap: 2, fontSize: '0.875rem' }}>
            <Typography variant="body2" color="text.secondary">
              Min: {minValue}
              {unit}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Max: {maxValue}
              {unit}
            </Typography>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );
};

export default GaugeWidget;
