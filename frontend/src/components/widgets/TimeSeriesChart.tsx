import React, { useMemo } from 'react';
import { Card, CardContent, CardHeader, Box, useTheme } from '@mui/material';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { TelemetryEntry } from '../../types';

interface TimeSeriesChartProps {
  title: string;
  data: { [key: string]: TelemetryEntry[] };
  keys: string[];
  colors?: string[];
  height?: number;
  showLegend?: boolean;
  yAxisLabel?: string;
  timeFormat?: 'time' | 'datetime';
}

const TimeSeriesChart: React.FC<TimeSeriesChartProps> = ({
  title,
  data,
  keys,
  colors,
  height = 300,
  showLegend = true,
  yAxisLabel,
  timeFormat = 'time',
}) => {
  const theme = useTheme();

  const defaultColors = [
    theme.palette.primary.main,
    theme.palette.secondary.main,
    theme.palette.success.main,
    theme.palette.warning.main,
    theme.palette.error.main,
    '#9c27b0',
    '#00bcd4',
    '#ff9800',
  ];

  const chartColors = colors || defaultColors;

  const chartData = useMemo(() => {
    const timestamps = new Set<number>();

    keys.forEach((key) => {
      data[key]?.forEach((entry) => {
        timestamps.add(entry.ts);
      });
    });

    const sortedTimestamps = Array.from(timestamps).sort((a, b) => a - b);

    return sortedTimestamps.map((ts) => {
      const point: { [key: string]: any } = { timestamp: ts };

      keys.forEach((key) => {
        const entry = data[key]?.find((e) => e.ts === ts);
        point[key] = entry?.value ?? null;
      });

      return point;
    });
  }, [data, keys]);

  const formatTimestamp = (ts: number) => {
    const date = new Date(ts);
    if (timeFormat === 'datetime') {
      return date.toLocaleString();
    }
    return date.toLocaleTimeString();
  };

  return (
    <Card>
      <CardHeader title={title} />
      <CardContent>
        <ResponsiveContainer width="100%" height={height}>
          <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke={theme.palette.divider} />
            <XAxis
              dataKey="timestamp"
              tickFormatter={formatTimestamp}
              stroke={theme.palette.text.secondary}
              tick={{ fontSize: 12 }}
            />
            <YAxis
              stroke={theme.palette.text.secondary}
              tick={{ fontSize: 12 }}
              label={
                yAxisLabel
                  ? {
                      value: yAxisLabel,
                      angle: -90,
                      position: 'insideLeft',
                      style: { textAnchor: 'middle' },
                    }
                  : undefined
              }
            />
            <Tooltip
              labelFormatter={formatTimestamp}
              contentStyle={{
                backgroundColor: theme.palette.background.paper,
                border: `1px solid ${theme.palette.divider}`,
                borderRadius: 4,
              }}
            />
            {showLegend && <Legend />}
            {keys.map((key, index) => (
              <Line
                key={key}
                type="monotone"
                dataKey={key}
                stroke={chartColors[index % chartColors.length]}
                dot={false}
                strokeWidth={2}
                connectNulls
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
};

export default TimeSeriesChart;
