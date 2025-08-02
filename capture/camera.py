import cv2
import time
from datetime import datetime
from pathlib import Path
import logging
from typing import Optional, Tuple
import numpy as np

from config.settings import settings

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Camera:
    """Webcam interface for capturing images."""
    
    def __init__(self, camera_index: int = None):
        self.camera_index = camera_index or settings.WEBCAM_INDEX
        self.cap = None
        self.is_initialized = False
        
    def initialize(self) -> bool:
        """Initialize the camera connection."""
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                logger.error(f"Failed to open camera at index {self.camera_index}")
                return False
            
            # Set camera properties for better quality
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_initialized = True
            logger.info(f"Camera initialized successfully at index {self.camera_index}")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing camera: {e}")
            return False
    
    def capture_image(self) -> Optional[Tuple[np.ndarray, str]]:
        """Capture a single image from the camera."""
        if not self.is_initialized:
            if not self.initialize():
                return None
        
        try:
            ret, frame = self.cap.read()
            if not ret:
                logger.error("Failed to capture image from camera")
                return None
            
            # Generate timestamp for filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"capture_{timestamp}.jpg"
            
            logger.info(f"Image captured successfully: {filename}")
            return frame, filename
            
        except Exception as e:
            logger.error(f"Error capturing image: {e}")
            return None
    
    def save_image(self, frame: np.ndarray, filename: str) -> Optional[Path]:
        """Save the captured image to disk."""
        try:
            # Ensure images directory exists
            settings.IMAGES_PATH.mkdir(parents=True, exist_ok=True)
            
            # Save image
            image_path = settings.IMAGES_PATH / filename
            success = cv2.imwrite(str(image_path), frame)
            
            if success:
                logger.info(f"Image saved to: {image_path}")
                return image_path
            else:
                logger.error(f"Failed to save image: {image_path}")
                return None
                
        except Exception as e:
            logger.error(f"Error saving image: {e}")
            return None
    
    def capture_and_save(self) -> Optional[Tuple[Path, datetime]]:
        """Capture and save an image, returning the file path and timestamp."""
        result = self.capture_image()
        if result is None:
            return None
        
        frame, filename = result
        image_path = self.save_image(frame, filename)
        
        if image_path:
            timestamp = datetime.now()
            return image_path, timestamp
        
        return None
    
    def is_active_hours(self) -> bool:
        """Check if current time is within active capture hours."""
        current_hour = datetime.now().hour
        return settings.CAPTURE_ACTIVE_HOURS_START <= current_hour <= settings.CAPTURE_ACTIVE_HOURS_END
    
    def release(self):
        """Release camera resources."""
        if self.cap:
            self.cap.release()
            self.is_initialized = False
            logger.info("Camera released")
    
    def __enter__(self):
        """Context manager entry."""
        self.initialize()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.release() 