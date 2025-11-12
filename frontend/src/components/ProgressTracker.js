import React, { useEffect, useState, useRef } from 'react';
import { Box, LinearProgress, Typography, Alert } from '@mui/material';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function ProgressTracker({ jobId, onComplete, onError }) {
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState('processing');
  const [message, setMessage] = useState('Starting...');
  const wsRef = useRef(null);

  useEffect(() => {
    // Connect to WebSocket for real-time updates
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsHost = process.env.REACT_APP_WS_HOST || 'localhost:8000';
    const wsUrl = `${wsProtocol}//${wsHost}/ws/progress/${jobId}`;
    const ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      console.log('WebSocket connected');
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        setProgress(data.progress || 0);
        setStatus(data.status || 'processing');
        setMessage(data.message || 'Processing...');

        if (data.status === 'completed') {
          const videoUrl = `${API_BASE_URL}/api/video/${jobId}`;
          onComplete(videoUrl);
          ws.close();
        } else if (data.status === 'failed') {
          onError(data.message || 'Video generation failed');
          ws.close();
        }
      } catch (err) {
        console.error('Error parsing WebSocket message:', err);
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      // Fallback to polling if WebSocket fails
      startPolling();
    };

    ws.onclose = () => {
      console.log('WebSocket closed');
    };

    wsRef.current = ws;

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [jobId, onComplete, onError]);

  const startPolling = () => {
    // Fallback polling mechanism
    const interval = setInterval(async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/api/status/${jobId}`);
        const data = await response.json();
        
        setProgress(data.progress || 0);
        setStatus(data.status || 'processing');
        setMessage(data.message || 'Processing...');

        if (data.status === 'completed') {
          const videoUrl = `${API_BASE_URL}/api/video/${jobId}`;
          onComplete(videoUrl);
          clearInterval(interval);
        } else if (data.status === 'failed') {
          onError(data.message || 'Video generation failed');
          clearInterval(interval);
        }
      } catch (err) {
        console.error('Polling error:', err);
      }
    }, 1000);

    return () => clearInterval(interval);
  };

  if (status === 'completed' || status === 'failed') {
    return null;
  }

  return (
    <Box sx={{ mb: 3 }}>
      <Typography variant="body2" sx={{ mb: 1, color: 'text.secondary' }}>
        {message}
      </Typography>
      <LinearProgress
        variant="determinate"
        value={progress}
        sx={{
          height: 8,
          borderRadius: 4,
          backgroundColor: 'rgba(255, 107, 53, 0.1)',
          '& .MuiLinearProgress-bar': {
            borderRadius: 4,
          },
        }}
      />
      <Typography variant="caption" sx={{ mt: 1, display: 'block', textAlign: 'center' }}>
        {progress}%
      </Typography>
    </Box>
  );
}

export default ProgressTracker;

