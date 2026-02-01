import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Grid,
  Typography,
  TextField,
  Button,
  Switch,
  FormControlLabel,
  Divider,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
} from '@mui/material';
import { Save as SaveIcon } from '@mui/icons-material';
import { PageHeader } from '../../components/shared';
import { useNotification } from '../../hooks';

const SettingsPage: React.FC = () => {
  const { showSuccess } = useNotification();

  const [generalSettings, setGeneralSettings] = useState({
    timezone: 'UTC',
    dateFormat: 'MM/DD/YYYY',
    language: 'en',
  });

  const [notificationSettings, setNotificationSettings] = useState({
    emailAlerts: true,
    pushNotifications: true,
    alarmNotifications: true,
    systemAlerts: false,
    weeklyReport: true,
  });

  const [displaySettings, setDisplaySettings] = useState({
    darkMode: false,
    compactView: false,
    showTelemetryTimestamp: true,
    chartAnimations: true,
  });

  const handleSaveGeneral = () => {
    localStorage.setItem('generalSettings', JSON.stringify(generalSettings));
    showSuccess('General settings saved');
  };

  const handleSaveNotifications = () => {
    localStorage.setItem('notificationSettings', JSON.stringify(notificationSettings));
    showSuccess('Notification settings saved');
  };

  const handleSaveDisplay = () => {
    localStorage.setItem('displaySettings', JSON.stringify(displaySettings));
    showSuccess('Display settings saved');
  };

  return (
    <Box>
      <PageHeader
        title="Settings"
        subtitle="Configure your application preferences"
        breadcrumbs={[{ label: 'Home', path: '/' }, { label: 'Settings' }]}
      />

      <Grid container spacing={3}>
        {/* General Settings */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                General Settings
              </Typography>
              <Divider sx={{ mb: 3 }} />

              <Grid container spacing={2}>
                <Grid item xs={12}>
                  <FormControl fullWidth>
                    <InputLabel>Timezone</InputLabel>
                    <Select
                      value={generalSettings.timezone}
                      label="Timezone"
                      onChange={(e) =>
                        setGeneralSettings({ ...generalSettings, timezone: e.target.value })
                      }
                    >
                      <MenuItem value="UTC">UTC</MenuItem>
                      <MenuItem value="America/New_York">Eastern Time</MenuItem>
                      <MenuItem value="America/Los_Angeles">Pacific Time</MenuItem>
                      <MenuItem value="Europe/London">London</MenuItem>
                      <MenuItem value="Asia/Tokyo">Tokyo</MenuItem>
                      <MenuItem value="Asia/Jakarta">Jakarta</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12}>
                  <FormControl fullWidth>
                    <InputLabel>Date Format</InputLabel>
                    <Select
                      value={generalSettings.dateFormat}
                      label="Date Format"
                      onChange={(e) =>
                        setGeneralSettings({ ...generalSettings, dateFormat: e.target.value })
                      }
                    >
                      <MenuItem value="MM/DD/YYYY">MM/DD/YYYY</MenuItem>
                      <MenuItem value="DD/MM/YYYY">DD/MM/YYYY</MenuItem>
                      <MenuItem value="YYYY-MM-DD">YYYY-MM-DD</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12}>
                  <FormControl fullWidth>
                    <InputLabel>Language</InputLabel>
                    <Select
                      value={generalSettings.language}
                      label="Language"
                      onChange={(e) =>
                        setGeneralSettings({ ...generalSettings, language: e.target.value })
                      }
                    >
                      <MenuItem value="en">English</MenuItem>
                      <MenuItem value="id">Bahasa Indonesia</MenuItem>
                      <MenuItem value="es">Español</MenuItem>
                      <MenuItem value="fr">Français</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12}>
                  <Button variant="contained" startIcon={<SaveIcon />} onClick={handleSaveGeneral}>
                    Save General Settings
                  </Button>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Notification Settings */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Notification Settings
              </Typography>
              <Divider sx={{ mb: 2 }} />

              <List>
                <ListItem>
                  <ListItemText
                    primary="Email Alerts"
                    secondary="Receive important alerts via email"
                  />
                  <ListItemSecondaryAction>
                    <Switch
                      checked={notificationSettings.emailAlerts}
                      onChange={(e) =>
                        setNotificationSettings({
                          ...notificationSettings,
                          emailAlerts: e.target.checked,
                        })
                      }
                    />
                  </ListItemSecondaryAction>
                </ListItem>
                <ListItem>
                  <ListItemText
                    primary="Push Notifications"
                    secondary="Browser push notifications"
                  />
                  <ListItemSecondaryAction>
                    <Switch
                      checked={notificationSettings.pushNotifications}
                      onChange={(e) =>
                        setNotificationSettings({
                          ...notificationSettings,
                          pushNotifications: e.target.checked,
                        })
                      }
                    />
                  </ListItemSecondaryAction>
                </ListItem>
                <ListItem>
                  <ListItemText
                    primary="Alarm Notifications"
                    secondary="Notify on new alarms"
                  />
                  <ListItemSecondaryAction>
                    <Switch
                      checked={notificationSettings.alarmNotifications}
                      onChange={(e) =>
                        setNotificationSettings({
                          ...notificationSettings,
                          alarmNotifications: e.target.checked,
                        })
                      }
                    />
                  </ListItemSecondaryAction>
                </ListItem>
                <ListItem>
                  <ListItemText
                    primary="System Alerts"
                    secondary="Maintenance and system notifications"
                  />
                  <ListItemSecondaryAction>
                    <Switch
                      checked={notificationSettings.systemAlerts}
                      onChange={(e) =>
                        setNotificationSettings({
                          ...notificationSettings,
                          systemAlerts: e.target.checked,
                        })
                      }
                    />
                  </ListItemSecondaryAction>
                </ListItem>
                <ListItem>
                  <ListItemText
                    primary="Weekly Report"
                    secondary="Receive weekly summary email"
                  />
                  <ListItemSecondaryAction>
                    <Switch
                      checked={notificationSettings.weeklyReport}
                      onChange={(e) =>
                        setNotificationSettings({
                          ...notificationSettings,
                          weeklyReport: e.target.checked,
                        })
                      }
                    />
                  </ListItemSecondaryAction>
                </ListItem>
              </List>

              <Button
                variant="contained"
                startIcon={<SaveIcon />}
                onClick={handleSaveNotifications}
                sx={{ mt: 2 }}
              >
                Save Notification Settings
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* Display Settings */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Display Settings
              </Typography>
              <Divider sx={{ mb: 2 }} />

              <Grid container spacing={2}>
                <Grid item xs={12} sm={6} md={3}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={displaySettings.darkMode}
                        onChange={(e) =>
                          setDisplaySettings({ ...displaySettings, darkMode: e.target.checked })
                        }
                      />
                    }
                    label="Dark Mode"
                  />
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={displaySettings.compactView}
                        onChange={(e) =>
                          setDisplaySettings({ ...displaySettings, compactView: e.target.checked })
                        }
                      />
                    }
                    label="Compact View"
                  />
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={displaySettings.showTelemetryTimestamp}
                        onChange={(e) =>
                          setDisplaySettings({
                            ...displaySettings,
                            showTelemetryTimestamp: e.target.checked,
                          })
                        }
                      />
                    }
                    label="Show Timestamps"
                  />
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={displaySettings.chartAnimations}
                        onChange={(e) =>
                          setDisplaySettings({
                            ...displaySettings,
                            chartAnimations: e.target.checked,
                          })
                        }
                      />
                    }
                    label="Chart Animations"
                  />
                </Grid>
                <Grid item xs={12}>
                  <Button variant="contained" startIcon={<SaveIcon />} onClick={handleSaveDisplay}>
                    Save Display Settings
                  </Button>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default SettingsPage;
