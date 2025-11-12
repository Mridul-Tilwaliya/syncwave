import os
import aiofiles
from pathlib import Path
from fastapi import UploadFile


class FileHandler:
    """Handle file uploads and storage."""
    
    MAX_FILE_SIZE = 2 * 1024 * 1024  # 2MB
    
    def __init__(self):
        self.upload_dir = Path("uploads")
        self.upload_dir.mkdir(exist_ok=True)
    
    async def save_upload(
        self, file: UploadFile, job_id: str, file_type: str
    ) -> str:
        """
        Save uploaded file.
        
        Args:
            file: Uploaded file
            job_id: Unique job identifier
            file_type: Type of file (image, audio)
            
        Returns:
            Path to saved file
        """
        # Validate file size
        content = await file.read()
        if len(content) > self.MAX_FILE_SIZE:
            raise ValueError(f"File size exceeds {self.MAX_FILE_SIZE / 1024 / 1024}MB limit")
        
        # Determine file extension
        ext = self._get_extension(file.filename)
        
        # Save file
        file_path = self.upload_dir / f"{job_id}_{file_type}{ext}"
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        
        return str(file_path)
    
    def _get_extension(self, filename: str) -> str:
        """Get file extension from filename."""
        if not filename:
            return ""
        
        ext = Path(filename).suffix.lower()
        
        # Map common extensions
        if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
            return ext
        elif ext in ['.mp3', '.wav', '.m4a', '.ogg']:
            return ext
        else:
            return ext or ".bin"

