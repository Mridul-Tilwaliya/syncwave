# Wav2Lip Setup Guide

This guide will help you set up Wav2Lip for production use.

## Prerequisites

- Python 3.8+
- CUDA-capable GPU (recommended) or CPU
- FFmpeg installed

## Installation Steps

### 1. Clone Wav2Lip Repository

```bash
cd backend
git clone https://github.com/Rudrabha/Wav2Lip.git
```

Or download from: https://github.com/Rudrabha/Wav2Lip

### 2. Install Wav2Lip Dependencies

```bash
cd Wav2Lip
pip install -r requirements.txt
```

### 3. Download Pre-trained Models

Download the following models and place them in `Wav2Lip/checkpoints/`:

1. **Wav2Lip GAN Model**: 
   - Download from: https://iiitaphyd-my.sharepoint.com/:u:/g/personal/radrabha_m_research_iiit_ac_in/Eb3LEzbfuKlJiR600XQ5xgB4jNQXEvNE3dEA6u_dj3n1vQ?e=n9ljGW
   - Save as: `checkpoints/wav2lip_gan.pth`

2. **Face Detection Model** (for face detection):
   - Download from: https://github.com/1adrianb/face-alignment/releases/download/v1.1.0/s3fd-619a316812.pth
   - Save as: `checkpoints/s3fd.pth` (or in face_alignment package location)

### 4. Download Face Alignment Model

```bash
pip install face-alignment
```

The face alignment model will be downloaded automatically on first use.

### 5. Update Service Configuration

Update `backend/app/services/wav2lip_service.py` to point to your Wav2Lip installation:

```python
def _find_wav2lip(self) -> Optional[str]:
    """Find Wav2Lip installation or setup path."""
    possible_paths = [
        "Wav2Lip",  # If cloned in backend directory
        os.path.join(os.path.dirname(__file__), "..", "..", "Wav2Lip"),
        # Add your custom path here
    ]
    # ... rest of the code
```

### 6. Test Wav2Lip

Test the installation:

```bash
cd Wav2Lip
python inference.py --checkpoint_path checkpoints/wav2lip_gan.pth --face <path_to_image> --audio <path_to_audio> --outfile output.mp4
```

## Alternative: Using Docker

If you prefer Docker, you can use a pre-built Wav2Lip Docker image:

```bash
docker pull rudrabha/wav2lip
```

Then modify the service to use Docker commands instead of direct Python execution.

## Notes

- **GPU vs CPU**: GPU is significantly faster (10-100x). CPU will work but be much slower.
- **Model Size**: The GAN model is ~430MB, ensure you have enough disk space.
- **Processing Time**: 
  - GPU: ~10-30 seconds for a 10-second video
  - CPU: ~5-15 minutes for a 10-second video

## Troubleshooting

1. **CUDA out of memory**: Reduce video resolution or use CPU mode
2. **Face not detected**: Ensure the image has a clear face, try different images
3. **Import errors**: Make sure all dependencies are installed in the same environment

