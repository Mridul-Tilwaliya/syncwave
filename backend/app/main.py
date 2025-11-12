from fastapi import FastAPI, UploadFile, File, Form, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from typing import Optional
import os
import uuid
import asyncio
from pathlib import Path

from app.services.tts_service import TTSService
from app.services.wav2lip_service import Wav2LipService
from app.utils.file_handler import FileHandler

app = FastAPI(title="Wav2Lip API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
tts_service = TTSService()
wav2lip_service = Wav2LipService()
file_handler = FileHandler()

# Create necessary directories
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("temp", exist_ok=True)


@app.get("/")
async def root():
    return {"message": "Wav2Lip API is running"}


@app.post("/api/generate-video")
async def generate_video(
    image: UploadFile = File(...),
    text: Optional[str] = Form(None),
    audio: Optional[UploadFile] = File(None),
):
    """
    Generate lip-synced video from image and either text or audio.
    """
    try:
        # Validate inputs
        if not text and not audio:
            return JSONResponse(
                status_code=400,
                content={"error": "Either text or audio file must be provided"}
            )
        
        if text and audio:
            return JSONResponse(
                status_code=400,
                content={"error": "Provide either text OR audio, not both"}
            )
        
        # Generate unique job ID
        job_id = str(uuid.uuid4())
        
        # Save uploaded image
        image_path = await file_handler.save_upload(image, job_id, "image")
        
        # Handle audio
        if text:
            # Convert text to speech
            audio_path = await tts_service.text_to_speech(text, job_id)
        else:
            # Save uploaded audio
            audio_path = await file_handler.save_upload(audio, job_id, "audio")
        
        # Generate video using Wav2Lip
        output_path = await wav2lip_service.generate_video(
            image_path, audio_path, job_id
        )
        
        return {
            "job_id": job_id,
            "video_url": f"/api/video/{job_id}",
            "status": "completed"
        }
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


@app.websocket("/ws/progress/{job_id}")
async def websocket_progress(websocket: WebSocket, job_id: str):
    """
    WebSocket endpoint for real-time progress updates.
    """
    await websocket.accept()
    
    try:
        while True:
            # Check job status
            status = wav2lip_service.get_job_status(job_id)
            
            await websocket.send_json(status)
            
            if status.get("status") in ["completed", "failed"]:
                break
            
            await asyncio.sleep(0.5)  # Update every 500ms
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({"error": str(e), "status": "failed"})


@app.get("/api/video/{job_id}")
async def get_video(job_id: str):
    """
    Retrieve generated video by job ID.
    """
    video_path = Path(f"outputs/{job_id}.mp4")
    
    if not video_path.exists():
        return JSONResponse(
            status_code=404,
            content={"error": "Video not found"}
        )
    
    return FileResponse(
        video_path,
        media_type="video/mp4",
        filename=f"{job_id}.mp4"
    )


@app.get("/api/status/{job_id}")
async def get_status(job_id: str):
    """
    Get job status.
    """
    status = wav2lip_service.get_job_status(job_id)
    return status

