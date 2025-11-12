from gtts import gTTS
import os
from pathlib import Path
import asyncio


class TTSService:
    """Text-to-Speech service using Google TTS (gTTS)."""
    
    def __init__(self):
        self.temp_dir = Path("temp")
        self.temp_dir.mkdir(exist_ok=True)
    
    async def text_to_speech(self, text: str, job_id: str) -> str:
        """
        Convert text to speech and save as audio file.
        
        Args:
            text: Text to convert
            job_id: Unique job identifier
            
        Returns:
            Path to generated audio file
        """
        # Run in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        audio_path = await loop.run_in_executor(
            None, self._generate_audio, text, job_id
        )
        return audio_path
    
    def _generate_audio(self, text: str, job_id: str) -> str:
        """Synchronous audio generation."""
        try:
            # Use English language (can be made configurable)
            tts = gTTS(text=text, lang='en', slow=False)
            
            audio_path = self.temp_dir / f"{job_id}_audio.mp3"
            tts.save(str(audio_path))
            
            # Convert MP3 to WAV if needed (Wav2Lip typically expects WAV)
            # For now, we'll let Wav2Lip handle the conversion
            return str(audio_path)
        
        except Exception as e:
            raise Exception(f"TTS generation failed: {str(e)}")

