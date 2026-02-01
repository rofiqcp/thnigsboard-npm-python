import React from 'react';
import { Card, CardContent, CardHeader, Box, Skeleton } from '@mui/material';

interface StatCardProps {
  title: string;
  value: string | number;
  icon?: React.ReactNode;
  color?: string;
  trend?: {
    value: number;
    label: string;
  };
  loading?: boolean;
}

const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  icon,
  color = '#1976d2',
  trend,
  loading = false,
}) => {
  return (
    <Card>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <Box>
            {loading ? (
              <>
                <Skeleton variant="text" width={80} height={20} />
                <Skeleton variant="text" width={120} height={48} />
              </>
            ) : (
              <>
                <Box
                  sx={{
                    color: 'text.secondary',
                    fontSize: '0.875rem',
                    fontWeight: 500,
                    textTransform: 'uppercase',
                    letterSpacing: 0.5,
                    mb: 0.5,
                  }}
                >
                  {title}
                </Box>
                <Box
                  sx={{
                    fontSize: '2rem',
                    fontWeight: 700,
                    lineHeight: 1.2,
                    color: color,
                  }}
                >
                  {value}
                </Box>
                {trend && (
                  <Box
                    sx={{
                      display: 'flex',
                      alignItems: 'center',
                      mt: 1,
                      fontSize: '0.875rem',
                      color: trend.value >= 0 ? 'success.main' : 'error.main',
                    }}
                  >
                    {trend.value >= 0 ? '+' : ''}
                    {trend.value}% {trend.label}
                  </Box>
                )}
              </>
            )}
          </Box>
          {icon && (
            <Box
              sx={{
                p: 1.5,
                borderRadius: 2,
                bgcolor: `${color}15`,
                color: color,
              }}
            >
              {icon}
            </Box>
          )}
        </Box>
      </CardContent>
    </Card>
  );
};

export default StatCard;
