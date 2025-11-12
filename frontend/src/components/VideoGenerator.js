import React, { useState, useRef } from 'react';
import {
  Card,
  CardContent,
  Box,
  Button,
  TextField,
  Typography,
  LinearProgress,
  Alert,
  Tabs,
  Tab,
  Paper,
} from '@mui/material';
import {
  CloudUpload as CloudUploadIcon,
  PlayArrow as PlayArrowIcon,
  Image as ImageIcon,
  Audiotrack as AudiotrackIcon,
} from '@mui/icons-material';
import axios from 'axios';
import VideoPlayer from './VideoPlayer';
import ProgressTracker from './ProgressTracker';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function VideoGenerator() {
  const [tabValue, setTabValue] = useState(0);
  const [imageFile, setImageFile] = useState(null);
  const [audioFile, setAudioFile] = useState(null);
  const [textInput, setTextInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [videoUrl, setVideoUrl] = useState(null);
  const [jobId, setJobId] = useState(null);
  const [progress, setProgress] = useState(0);
  
  const imageInputRef = useRef(null);
  const audioInputRef = useRef(null);

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
    setError(null);
    setVideoUrl(null);
    setJobId(null);
  };

  const handleImageSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      if (file.size > 2 * 1024 * 1024) {
        setError('Image file size must be less than 2MB');
        return;
      }
      setImageFile(file);
      setError(null);
    }
  };

  const handleAudioSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      if (file.size > 2 * 1024 * 1024) {
        setError('Audio file size must be less than 2MB');
        return;
      }
      setAudioFile(file);
      setError(null);
    }
  };

  const handleGenerate = async () => {
    if (!imageFile) {
      setError('Please select an image file');
      return;
    }

    if (tabValue === 0 && !textInput.trim()) {
      setError('Please enter text to convert to speech');
      return;
    }

    if (tabValue === 1 && !audioFile) {
      setError('Please select an audio file');
      return;
    }

    setLoading(true);
    setError(null);
    setVideoUrl(null);
    setProgress(0);

    try {
      const formData = new FormData();
      formData.append('image', imageFile);

      if (tabValue === 0) {
        formData.append('text', textInput);
      } else {
        formData.append('audio', audioFile);
      }

      const response = await axios.post(
        `${API_BASE_URL}/api/generate-video`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      );

      const newJobId = response.data.job_id;
      setJobId(newJobId);

      // Start progress tracking
      if (newJobId) {
        // Progress will be handled by ProgressTracker component
        // Video URL will be set when job completes
        const videoUrl = `${API_BASE_URL}/api/video/${newJobId}`;
        setVideoUrl(videoUrl);
        setLoading(false);
      }
    } catch (err) {
      setError(
        err.response?.data?.error || err.message || 'Failed to generate video'
      );
      setLoading(false);
    }
  };

  return (
    <Box>
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Tabs
            value={tabValue}
            onChange={handleTabChange}
            sx={{ mb: 3 }}
            indicatorColor="primary"
            textColor="primary"
          >
            <Tab label="Text to Speech" icon={<AudiotrackIcon />} iconPosition="start" />
            <Tab label="Upload Audio" icon={<CloudUploadIcon />} iconPosition="start" />
          </Tabs>

          {/* Image Upload */}
          <Box sx={{ mb: 3 }}>
            <input
              ref={imageInputRef}
              type="file"
              accept="image/*"
              onChange={handleImageSelect}
              style={{ display: 'none' }}
            />
            <Button
              variant="outlined"
              fullWidth
              startIcon={<ImageIcon />}
              onClick={() => imageInputRef.current?.click()}
              sx={{ mb: 2, py: 2 }}
            >
              {imageFile ? imageFile.name : 'Select Image (Max 2MB)'}
            </Button>
          </Box>

          {/* Text Input Tab */}
          {tabValue === 0 && (
            <Box sx={{ mb: 3 }}>
              <TextField
                fullWidth
                multiline
                rows={4}
                label="Enter text to convert to speech"
                value={textInput}
                onChange={(e) => setTextInput(e.target.value)}
                placeholder="Type your text here..."
                variant="outlined"
              />
            </Box>
          )}

          {/* Audio Upload Tab */}
          {tabValue === 1 && (
            <Box sx={{ mb: 3 }}>
              <input
                ref={audioInputRef}
                type="file"
                accept="audio/*"
                onChange={handleAudioSelect}
                style={{ display: 'none' }}
              />
              <Button
                variant="outlined"
                fullWidth
                startIcon={<AudiotrackIcon />}
                onClick={() => audioInputRef.current?.click()}
                sx={{ mb: 2, py: 2 }}
              >
                {audioFile ? audioFile.name : 'Select Audio File (Max 2MB)'}
              </Button>
            </Box>
          )}

          {/* Generate Button */}
          <Button
            variant="contained"
            fullWidth
            size="large"
            startIcon={<PlayArrowIcon />}
            onClick={handleGenerate}
            disabled={loading}
            sx={{ py: 1.5 }}
          >
            {loading ? 'Generating...' : 'Generate Video'}
          </Button>

          {/* Error Display */}
          {error && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {error}
            </Alert>
          )}

          {/* Loading Progress */}
          {loading && (
            <Box sx={{ mt: 2 }}>
              <LinearProgress />
              <Typography variant="body2" sx={{ mt: 1, textAlign: 'center' }}>
                Processing...
              </Typography>
            </Box>
          )}
        </CardContent>
      </Card>

      {/* Progress Tracker */}
      {jobId && (
        <ProgressTracker
          jobId={jobId}
          onComplete={(videoUrl) => {
            setVideoUrl(videoUrl);
            setLoading(false);
          }}
          onError={(error) => {
            setError(error);
            setLoading(false);
          }}
        />
      )}

      {/* Video Player */}
      {videoUrl && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Generated Video
            </Typography>
            <VideoPlayer videoUrl={videoUrl} />
          </CardContent>
        </Card>
      )}
    </Box>
  );
}

export default VideoGenerator;

