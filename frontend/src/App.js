import React from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Container from '@mui/material/Container';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import VideoGenerator from './components/VideoGenerator';

const theme = createTheme({
  palette: {
    primary: {
      main: '#ff6b35',
      light: '#ff8c5a',
      dark: '#e55a2b',
      contrastText: '#ffffff',
    },
    secondary: {
      main: '#f7931e',
      light: '#f9a84a',
      dark: '#d67a0a',
    },
    background: {
      default: '#fff5f0',
      paper: '#ffffff',
    },
  },
  typography: {
    h1: {
      fontWeight: 700,
      color: '#ffffff',
    },
    h2: {
      fontWeight: 600,
    },
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          textTransform: 'none',
          padding: '10px 24px',
          fontWeight: 600,
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 16,
          boxShadow: '0 4px 20px rgba(255, 107, 53, 0.15)',
        },
      },
    },
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box
        sx={{
          minHeight: '100vh',
          background: 'linear-gradient(135deg, #ff6b35 0%, #f7931e 100%)',
          py: 4,
        }}
      >
        <Container maxWidth="lg">
          <Box sx={{ textAlign: 'center', mb: 4 }}>
            <Typography variant="h1" component="h1" gutterBottom>
              SyncWave
            </Typography>
            <Typography variant="h5" sx={{ color: '#ffffff', opacity: 0.9 }}>
              Generate Lip-Synced Videos with AI
            </Typography>
          </Box>
          <VideoGenerator />
        </Container>
      </Box>
    </ThemeProvider>
  );
}

export default App;

