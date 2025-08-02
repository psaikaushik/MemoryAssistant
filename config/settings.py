import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application settings and configuration."""
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # Capture Settings
    CAPTURE_INTERVAL = int(os.getenv("CAPTURE_INTERVAL", "300"))  # 5 minutes
    CAPTURE_ACTIVE_HOURS_START = int(os.getenv("CAPTURE_ACTIVE_HOURS_START", "8"))
    CAPTURE_ACTIVE_HOURS_END = int(os.getenv("CAPTURE_ACTIVE_HOURS_END", "22"))
    WEBCAM_INDEX = int(os.getenv("WEBCAM_INDEX", "0"))
    
    # Database and Storage Paths
    BASE_DIR = Path(__file__).parent.parent
    DATABASE_PATH = BASE_DIR / "data" / "database" / "memories.db"
    IMAGES_PATH = BASE_DIR / "data" / "images"
    EMBEDDINGS_PATH = BASE_DIR / "data" / "embeddings"
    
    # YOLO Settings
    YOLO_MODEL = os.getenv("YOLO_MODEL", "yolov8n.pt")
    CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.5"))
    
    # Streamlit Settings
    STREAMLIT_SERVER_PORT = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))
    STREAMLIT_SERVER_ADDRESS = os.getenv("STREAMLIT_SERVER_ADDRESS", "localhost")
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories if they don't exist."""
        cls.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
        cls.IMAGES_PATH.mkdir(parents=True, exist_ok=True)
        cls.EMBEDDINGS_PATH.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def validate_config(cls):
        """Validate that all required settings are properly configured."""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required. Please set it in your .env file.")
        
        if not cls.DATABASE_PATH.parent.exists():
            cls.create_directories()

# Global settings instance
settings = Settings() 