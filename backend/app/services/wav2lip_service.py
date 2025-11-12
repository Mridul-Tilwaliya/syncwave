import os
import subprocess
import json
from pathlib import Path
from typing import Dict, Optional
import asyncio


class Wav2LipService:
    """Service for generating lip-synced videos using Wav2Lip."""
    
    def __init__(self):
        self.output_dir = Path("outputs")
        self.output_dir.mkdir(exist_ok=True)
        self.job_status: Dict[str, Dict] = {}
        
        # Check if Wav2Lip is available
        self.wav2lip_path = self._find_wav2lip()
    
    def _find_wav2lip(self) -> Optional[str]:
        """Find Wav2Lip installation or setup path."""
        # Check common locations
        possible_paths = [
            "wav2lip",
            "Wav2Lip",
            os.path.join(os.path.expanduser("~"), "Wav2Lip"),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # If not found, we'll use a simplified approach
        # In production, you'd clone and setup Wav2Lip properly
        return None
    
    async def generate_video(
        self, image_path: str, audio_path: str, job_id: str
    ) -> str:
        """
        Generate lip-synced video.
        
        Args:
            image_path: Path to input image
            audio_path: Path to input audio
            job_id: Unique job identifier
            
        Returns:
            Path to generated video
        """
        self.job_status[job_id] = {
            "status": "processing",
            "progress": 0,
            "message": "Starting video generation..."
        }
        
        try:
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            output_path = await loop.run_in_executor(
                None, self._run_wav2lip, image_path, audio_path, job_id
            )
            
            self.job_status[job_id] = {
                "status": "completed",
                "progress": 100,
                "message": "Video generation completed",
                "video_path": output_path
            }
            
            return output_path
        
        except Exception as e:
            self.job_status[job_id] = {
                "status": "failed",
                "progress": 0,
                "message": f"Error: {str(e)}"
            }
            raise
    
    def _run_wav2lip(
        self, image_path: str, audio_path: str, job_id: str
    ) -> str:
        """Synchronous Wav2Lip execution."""
        output_path = self.output_dir / f"{job_id}.mp4"
        
        # Update progress
        self._update_progress(job_id, 10, "Preparing files...")
        
        # Check if actual Wav2Lip is available
        if self.wav2lip_path and os.path.exists(os.path.join(self.wav2lip_path, "inference.py")):
            # Use actual Wav2Lip
            self._update_progress(job_id, 20, "Running Wav2Lip inference...")
            return self._run_actual_wav2lip(image_path, audio_path, job_id, output_path)
        else:
            # Use placeholder (simplified video generation)
            self._update_progress(job_id, 30, "Generating video (placeholder mode)...")
            self._create_placeholder_video(image_path, audio_path, str(output_path), job_id)
            return str(output_path)
    
    def _update_progress(self, job_id: str, progress: int, message: str):
        """Update job progress."""
        if job_id in self.job_status:
            self.job_status[job_id].update({
                "progress": progress,
                "message": message
            })
    
    def _run_actual_wav2lip(
        self, image_path: str, audio_path: str, job_id: str, output_path: Path
    ) -> str:
        """Run actual Wav2Lip inference (when properly set up)."""
        try:
            # This would run the actual Wav2Lip inference script
            # Example command:
            # python inference.py --checkpoint_path wav2lip_gan.pth --face {image_path} --audio {audio_path} --outfile {output_path}
            
            inference_script = os.path.join(self.wav2lip_path, "inference.py")
            checkpoint_path = os.path.join(self.wav2lip_path, "checkpoints", "wav2lip_gan.pth")
            
            if not os.path.exists(checkpoint_path):
                raise Exception("Wav2Lip checkpoint not found. Please download the model.")
            
            self._update_progress(job_id, 50, "Processing with Wav2Lip model...")
            
            # Run inference
            result = subprocess.run(
                [
                    "python", inference_script,
                    "--checkpoint_path", checkpoint_path,
                    "--face", image_path,
                    "--audio", audio_path,
                    "--outfile", str(output_path)
                ],
                capture_output=True,
                text=True,
                check=True
            )
            
            self._update_progress(job_id, 90, "Finalizing video...")
            
            if not output_path.exists():
                raise Exception("Video generation failed - output file not created")
            
            return str(output_path)
        
        except subprocess.CalledProcessError as e:
            raise Exception(f"Wav2Lip inference failed: {e.stderr}")
        except Exception as e:
            raise Exception(f"Wav2Lip execution failed: {str(e)}")
    
    def _create_placeholder_video(
        self, image_path: str, audio_path: str, output_path: str, job_id: str
    ):
        """Create a placeholder video (to be replaced with actual Wav2Lip)."""
        try:
            # Try using moviepy first (better quality)
            from moviepy.editor import ImageClip, AudioFileClip
            
            self._update_progress(job_id, 40, "Loading audio...")
            audio_clip = AudioFileClip(audio_path)
            duration = audio_clip.duration
            
            self._update_progress(job_id, 60, "Creating video from image...")
            video_clip = ImageClip(image_path, duration=duration)
            video_clip = video_clip.set_audio(audio_clip)
            
            self._update_progress(job_id, 70, "Rendering video...")
            video_clip.write_videofile(
                output_path,
                fps=25,
                codec='libx264',
                audio_codec='aac',
                verbose=False,
                logger=None
            )
            
            # Cleanup
            audio_clip.close()
            video_clip.close()
            self._update_progress(job_id, 85, "Video generation complete!")
        
        except ImportError:
            # Fallback: Use ffmpeg command line
            self._update_progress(job_id, 40, "Using FFmpeg to create video...")
            import subprocess
            
            # Create video (simplified - in production use Wav2Lip)
            subprocess.run(
                [
                    "ffmpeg", "-loop", "1", "-i", image_path,
                    "-i", audio_path, "-c:v", "libx264",
                    "-tune", "stillimage", "-c:a", "aac",
                    "-b:a", "192k", "-pix_fmt", "yuv420p",
                    "-shortest", "-y", output_path
                ],
                check=True,
                capture_output=True
            )
            self._update_progress(job_id, 85, "Video generation complete!")
    
    def get_job_status(self, job_id: str) -> Dict:
        """Get current status of a job."""
        return self.job_status.get(job_id, {
            "status": "not_found",
            "progress": 0,
            "message": "Job not found"
        })

