import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Paper,
  Button,
  IconButton,
  Drawer,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Typography,
  Divider,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Tooltip,
  Alert,
} from '@mui/material';
import {
  Save as SaveIcon,
  ArrowBack as ArrowBackIcon,
  Add as AddIcon,
  Delete as DeleteIcon,
  PlayArrow as PlayIcon,
  CheckCircle as CheckCircleIcon,
  Mail as MailIcon,
  Storage as StorageIcon,
  Functions as FunctionsIcon,
  FilterAlt as FilterIcon,
  Settings as SettingsIcon,
  Webhook as WebhookIcon,
} from '@mui/icons-material';
import { PageHeader } from '../../components/shared';
import { ruleChainService } from '../../services/api';
import { RuleChain, RuleNode, RuleNodeType } from '../../types';

interface NodePosition {
  x: number;
  y: number;
}

interface CanvasNode extends RuleNode {
  position: NodePosition;
}

interface Connection {
  id: string;
  sourceId: string;
  targetId: string;
  type: string;
}

const nodeTypeConfig: Record<string, { icon: React.ReactNode; color: string }> = {
  FILTER: { icon: <FilterIcon />, color: '#2196f3' },
  ENRICHMENT: { icon: <StorageIcon />, color: '#4caf50' },
  TRANSFORMATION: { icon: <FunctionsIcon />, color: '#ff9800' },
  ACTION: { icon: <PlayIcon />, color: '#f44336' },
  EXTERNAL: { icon: <WebhookIcon />, color: '#9c27b0' },
};

const RuleChainEditor: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const canvasRef = useRef<HTMLDivElement>(null);

  const [ruleChain, setRuleChain] = useState<RuleChain | null>(null);
  const [nodes, setNodes] = useState<CanvasNode[]>([]);
  const [connections, setConnections] = useState<Connection[]>([]);
  const [selectedNode, setSelectedNode] = useState<CanvasNode | null>(null);
  const [drawerOpen, setDrawerOpen] = useState(true);
  const [nodeDialogOpen, setNodeDialogOpen] = useState(false);
  const [isDragging, setIsDragging] = useState(false);
  const [dragOffset, setDragOffset] = useState({ x: 0, y: 0 });
  const [hasChanges, setHasChanges] = useState(false);

  const [nodeForm, setNodeForm] = useState({
    name: '',
    type: 'FILTER' as RuleNodeType,
    configuration: {},
  });

  const fetchRuleChain = useCallback(async () => {
    if (!id) return;
    try {
      const data = await ruleChainService.getById(id);
      setRuleChain(data);
      
      // Mock nodes for demonstration
      setNodes([
        {
          id: 'input',
          name: 'Input',
          type: 'INPUT',
          configuration: {},
          position: { x: 100, y: 200 },
        } as CanvasNode,
        {
          id: 'filter1',
          name: 'Check Telemetry',
          type: 'FILTER',
          configuration: { jsScript: 'return msg.temperature > 30;' },
          position: { x: 300, y: 100 },
        } as CanvasNode,
        {
          id: 'transform1',
          name: 'Transform Data',
          type: 'TRANSFORMATION',
          configuration: {},
          position: { x: 300, y: 300 },
        } as CanvasNode,
        {
          id: 'action1',
          name: 'Create Alarm',
          type: 'ACTION',
          configuration: { alarmType: 'HIGH_TEMPERATURE' },
          position: { x: 500, y: 100 },
        } as CanvasNode,
        {
          id: 'save1',
          name: 'Save Telemetry',
          type: 'ACTION',
          configuration: {},
          position: { x: 500, y: 300 },
        } as CanvasNode,
      ]);
      
      setConnections([
        { id: 'c1', sourceId: 'input', targetId: 'filter1', type: 'True' },
        { id: 'c2', sourceId: 'input', targetId: 'transform1', type: 'False' },
        { id: 'c3', sourceId: 'filter1', targetId: 'action1', type: 'True' },
        { id: 'c4', sourceId: 'transform1', targetId: 'save1', type: 'Success' },
      ]);
    } catch (error) {
      console.error('Failed to fetch rule chain:', error);
    }
  }, [id]);

  useEffect(() => {
    fetchRuleChain();
  }, [fetchRuleChain]);

  const handleNodeMouseDown = (e: React.MouseEvent, node: CanvasNode) => {
    e.preventDefault();
    setSelectedNode(node);
    setIsDragging(true);
    const rect = (e.target as HTMLElement).getBoundingClientRect();
    setDragOffset({
      x: e.clientX - rect.left,
      y: e.clientY - rect.top,
    });
  };

  const handleCanvasMouseMove = (e: React.MouseEvent) => {
    if (!isDragging || !selectedNode || !canvasRef.current) return;

    const rect = canvasRef.current.getBoundingClientRect();
    const newX = e.clientX - rect.left - dragOffset.x;
    const newY = e.clientY - rect.top - dragOffset.y;

    setNodes(nodes.map(n => 
      n.id === selectedNode.id 
        ? { ...n, position: { x: Math.max(0, newX), y: Math.max(0, newY) } }
        : n
    ));
    setHasChanges(true);
  };

  const handleCanvasMouseUp = () => {
    setIsDragging(false);
  };

  const handleAddNode = () => {
    setNodeForm({
      name: '',
      type: 'FILTER',
      configuration: {},
    });
    setNodeDialogOpen(true);
  };

  const handleSaveNode = () => {
    const newNode: CanvasNode = {
      id: `node_${Date.now()}`,
      name: nodeForm.name,
      type: nodeForm.type,
      configuration: nodeForm.configuration,
      position: { x: 200, y: 200 },
    };
    setNodes([...nodes, newNode]);
    setNodeDialogOpen(false);
    setHasChanges(true);
  };

  const handleDeleteNode = () => {
    if (!selectedNode || selectedNode.id === 'input') return;
    setNodes(nodes.filter(n => n.id !== selectedNode.id));
    setConnections(connections.filter(c => 
      c.sourceId !== selectedNode.id && c.targetId !== selectedNode.id
    ));
    setSelectedNode(null);
    setHasChanges(true);
  };

  const handleSaveRuleChain = async () => {
    if (!ruleChain) return;
    try {
      await ruleChainService.update(ruleChain.id, {
        ...ruleChain,
        // In a real app, we'd save nodes and connections
      });
      setHasChanges(false);
    } catch (error) {
      console.error('Failed to save rule chain:', error);
    }
  };

  const renderConnections = () => {
    return connections.map(conn => {
      const source = nodes.find(n => n.id === conn.sourceId);
      const target = nodes.find(n => n.id === conn.targetId);
      if (!source || !target) return null;

      const x1 = source.position.x + 80;
      const y1 = source.position.y + 25;
      const x2 = target.position.x;
      const y2 = target.position.y + 25;

      return (
        <svg
          key={conn.id}
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            width: '100%',
            height: '100%',
            pointerEvents: 'none',
          }}
        >
          <defs>
            <marker
              id={`arrow-${conn.id}`}
              markerWidth="10"
              markerHeight="10"
              refX="9"
              refY="3"
              orient="auto"
              markerUnits="strokeWidth"
            >
              <path d="M0,0 L0,6 L9,3 z" fill="#666" />
            </marker>
          </defs>
          <path
            d={`M ${x1} ${y1} C ${x1 + 50} ${y1}, ${x2 - 50} ${y2}, ${x2} ${y2}`}
            stroke="#666"
            strokeWidth="2"
            fill="none"
            markerEnd={`url(#arrow-${conn.id})`}
          />
          <text
            x={(x1 + x2) / 2}
            y={(y1 + y2) / 2 - 10}
            fill="#666"
            fontSize="12"
            textAnchor="middle"
          >
            {conn.type}
          </text>
        </svg>
      );
    });
  };

  return (
    <Box sx={{ height: 'calc(100vh - 120px)', display: 'flex', flexDirection: 'column' }}>
      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2, gap: 2 }}>
        <IconButton onClick={() => navigate('/rule-chains')}>
          <ArrowBackIcon />
        </IconButton>
        <Typography variant="h5" sx={{ flex: 1 }}>
          {ruleChain?.name || 'Rule Chain Editor'}
        </Typography>
        {hasChanges && (
          <Chip label="Unsaved changes" color="warning" size="small" />
        )}
        <Button
          variant="contained"
          startIcon={<SaveIcon />}
          onClick={handleSaveRuleChain}
          disabled={!hasChanges}
        >
          Save
        </Button>
      </Box>

      <Box sx={{ display: 'flex', flex: 1, gap: 2 }}>
        {/* Sidebar */}
        <Paper sx={{ width: 250, p: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            Node Types
          </Typography>
          <List dense>
            {Object.entries(nodeTypeConfig).map(([type, config]) => (
              <ListItem
                key={type}
                button
                onClick={() => {
                  setNodeForm({ ...nodeForm, type: type as RuleNodeType });
                  setNodeDialogOpen(true);
                }}
              >
                <ListItemIcon sx={{ color: config.color }}>
                  {config.icon}
                </ListItemIcon>
                <ListItemText primary={type} />
              </ListItem>
            ))}
          </List>
          
          <Divider sx={{ my: 2 }} />
          
          {selectedNode && selectedNode.id !== 'input' && (
            <Box>
              <Typography variant="subtitle2" gutterBottom>
                Selected Node
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {selectedNode.name}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Type: {selectedNode.type}
              </Typography>
              <Box sx={{ mt: 2 }}>
                <Button
                  size="small"
                  startIcon={<SettingsIcon />}
                  onClick={() => {
                    setNodeForm({
                      name: selectedNode.name,
                      type: selectedNode.type as RuleNodeType,
                      configuration: selectedNode.configuration,
                    });
                    setNodeDialogOpen(true);
                  }}
                >
                  Configure
                </Button>
                <Button
                  size="small"
                  color="error"
                  startIcon={<DeleteIcon />}
                  onClick={handleDeleteNode}
                >
                  Delete
                </Button>
              </Box>
            </Box>
          )}
        </Paper>

        {/* Canvas */}
        <Paper
          ref={canvasRef}
          sx={{
            flex: 1,
            position: 'relative',
            overflow: 'hidden',
            bgcolor: '#f5f5f5',
            backgroundImage: 'radial-gradient(#ccc 1px, transparent 1px)',
            backgroundSize: '20px 20px',
          }}
          onMouseMove={handleCanvasMouseMove}
          onMouseUp={handleCanvasMouseUp}
          onMouseLeave={handleCanvasMouseUp}
        >
          {renderConnections()}
          
          {nodes.map(node => (
            <Box
              key={node.id}
              sx={{
                position: 'absolute',
                left: node.position.x,
                top: node.position.y,
                width: 160,
                bgcolor: 'white',
                border: '2px solid',
                borderColor: selectedNode?.id === node.id 
                  ? 'primary.main' 
                  : nodeTypeConfig[node.type]?.color || '#ccc',
                borderRadius: 1,
                p: 1,
                cursor: node.id === 'input' ? 'default' : 'move',
                boxShadow: selectedNode?.id === node.id ? 3 : 1,
                '&:hover': {
                  boxShadow: 3,
                },
              }}
              onMouseDown={(e) => node.id !== 'input' && handleNodeMouseDown(e, node)}
              onClick={() => setSelectedNode(node)}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Box sx={{ color: nodeTypeConfig[node.type]?.color || '#666' }}>
                  {nodeTypeConfig[node.type]?.icon || <SettingsIcon />}
                </Box>
                <Box>
                  <Typography variant="body2" fontWeight="medium">
                    {node.name}
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    {node.type}
                  </Typography>
                </Box>
              </Box>
            </Box>
          ))}
        </Paper>
      </Box>

      {/* Node Dialog */}
      <Dialog
        open={nodeDialogOpen}
        onClose={() => setNodeDialogOpen(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>
          {selectedNode ? 'Edit Node' : 'Add Node'}
        </DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            label="Name"
            value={nodeForm.name}
            onChange={(e) => setNodeForm({ ...nodeForm, name: e.target.value })}
            margin="normal"
          />
          <FormControl fullWidth margin="normal">
            <InputLabel>Type</InputLabel>
            <Select
              value={nodeForm.type}
              label="Type"
              onChange={(e) => setNodeForm({ ...nodeForm, type: e.target.value as RuleNodeType })}
            >
              <MenuItem value="FILTER">Filter</MenuItem>
              <MenuItem value="ENRICHMENT">Enrichment</MenuItem>
              <MenuItem value="TRANSFORMATION">Transformation</MenuItem>
              <MenuItem value="ACTION">Action</MenuItem>
              <MenuItem value="EXTERNAL">External</MenuItem>
            </Select>
          </FormControl>
          <Alert severity="info" sx={{ mt: 2 }}>
            Node configuration options depend on the node type. Additional settings can be configured after adding the node.
          </Alert>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setNodeDialogOpen(false)}>Cancel</Button>
          <Button
            onClick={handleSaveNode}
            variant="contained"
            disabled={!nodeForm.name}
          >
            {selectedNode ? 'Update' : 'Add'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default RuleChainEditor;
