import React from 'react';
import { Box, Paper } from '@mui/material';

function VideoPlayer({ videoUrl }) {
  return (
    <Paper
      sx={{
        position: 'relative',
        paddingTop: '56.25%', // 16:9 aspect ratio
        backgroundColor: '#000',
        borderRadius: 2,
        overflow: 'hidden',
        mt: 2,
      }}
    >
      <Box
        component="video"
        controls
        autoPlay
        sx={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
        }}
      >
        <source src={videoUrl} type="video/mp4" />
        Your browser does not support the video tag.
      </Box>
    </Paper>
  );
}

export default VideoPlayer;

