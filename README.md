# SyncWave - Wav2Lip Video Generator

A full-stack application for generating lip-synced videos using Wav2Lip, with support for text-to-speech conversion and audio file uploads.

## Features

- 🎤 **Text-to-Speech**: Convert text to speech using Google TTS (gTTS)
- 🎵 **Audio Upload**: Upload your own audio files
- 🖼️ **Image Upload**: Upload face images for lip-syncing
- 🎬 **Video Generation**: Generate lip-synced videos using Wav2Lip
- 📊 **Real-time Progress**: WebSocket-based progress tracking
- 🎨 **Modern UI**: Material-UI with orange theme

## Project Structure

```
syncwave/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── main.py           # FastAPI application
│   │   ├── services/         # Business logic services
│   │   │   ├── tts_service.py
│   │   │   └── wav2lip_service.py
│   │   └── utils/            # Utility functions
│   │       └── file_handler.py
│   └── requirements.txt
├── frontend/          # React frontend
│   ├── src/
│   │   ├── App.js
│   │   ├── components/
│   │   │   ├── VideoGenerator.js
│   │   │   ├── VideoPlayer.js
│   │   │   └── ProgressTracker.js
│   │   └── index.js
│   └── package.json
└── README.md
```

## Prerequisites

- Python 3.8+
- Node.js 16+
- FFmpeg (for video processing)
- (Optional) CUDA-capable GPU for faster Wav2Lip processing

## Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
- Windows:
```bash
venv\Scripts\activate
```
- Linux/Mac:
```bash
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Install FFmpeg:
- Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
- Linux: `sudo apt-get install ffmpeg`
- Mac: `brew install ffmpeg`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

## Running the Application

### Start Backend Server

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### Start Frontend Development Server

```bash
cd frontend
npm start
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### POST `/api/generate-video`
Generate a lip-synced video.

**Request:**
- `image`: Image file (multipart/form-data)
- `text`: Text string (optional, if using TTS)
- `audio`: Audio file (optional, if not using TTS)

**Response:**
```json
{
  "job_id": "uuid",
  "video_url": "/api/video/{job_id}",
  "status": "completed"
}
```

### GET `/api/video/{job_id}`
Retrieve generated video by job ID.

### WebSocket `/ws/progress/{job_id}`
Real-time progress updates for video generation.

## Wav2Lip Setup (Advanced)

For production use, you'll need to properly set up Wav2Lip:

1. Clone the Wav2Lip repository:
```bash
git clone https://github.com/Rudrabha/Wav2Lip.git
```

2. Download pre-trained models:
- Download `wav2lip_gan.pth` from the Wav2Lip repository
- Download face detection model

3. Update `wav2lip_service.py` to use the actual Wav2Lip inference script.

**Note:** The current implementation uses a placeholder video generation method. For production, integrate the actual Wav2Lip model.

## File Size Limits

- Maximum file size: 2MB per file
- Supported image formats: JPG, PNG, GIF, BMP
- Supported audio formats: MP3, WAV, M4A, OGG
- Output format: MP4

## Development Notes

- The backend uses FastAPI with async support for better performance
- WebSocket is used for real-time progress updates
- File uploads are stored locally in the `uploads/` directory
- Generated videos are stored in the `outputs/` directory
- Temporary files (TTS audio) are stored in the `temp/` directory

## Troubleshooting

1. **FFmpeg not found**: Ensure FFmpeg is installed and in your PATH
2. **Port already in use**: Change the port in the uvicorn command or React scripts
3. **CORS errors**: Ensure the backend CORS settings match your frontend URL
4. **WebSocket connection failed**: Check that the backend is running and WebSocket support is enabled

## Implementation Findings

See [FINDINGS.md](./FINDINGS.md) for a detailed list of positive findings and limitations discovered during implementation.

## License

This project is for educational purposes.

