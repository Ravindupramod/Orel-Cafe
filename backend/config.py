"""
Configuration settings for Video Analytics Backend
"""
import os

class Config:
    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = r"C:\Users\ravindup\Desktop\Caffe\Data"
    OUTPUT_DIR = os.path.join(BASE_DIR, "output")
    DB_PATH = os.path.join(BASE_DIR, "analytics.db")
    
    # YOLO Model Settings (Using YOLOv8 for stable testing)
    MODEL_NAME = "yolov8n.pt"  # Options: yolov8n, yolov8s, yolov8m, yolov8l, yolov8x (auto-downloads)
    CONFIDENCE_THRESHOLD = 0.5
    IOU_THRESHOLD = 0.45
    PERSON_CLASS_ID = 0  # COCO dataset person class
    
    # Video Processing
    FRAME_SKIP = 2  # Process every Nth frame for performance
    MAX_FPS = 30
    VIDEO_RESOLUTION = (1920, 1080)
    
    # Tracking Settings
    TRACK_MAX_AGE = 30  # frames before track is deleted
    TRACK_MIN_HITS = 3  # minimum hits before track is confirmed
    
    # Zone Settings
    HYSTERESIS_DEFAULT = 50  # pixels
    ZONE_LINE_THICKNESS = 2
    ZONE_COLOR = (59, 130, 246)  # Primary blue from design system
    
    # Analytics
    OCCUPANCY_UPDATE_INTERVAL = 1.0  # seconds
    EVENT_RETENTION_DAYS = 30
    
    # API Settings
    API_HOST = "0.0.0.0"
    API_PORT = 5000
    DEBUG = True
    CORS_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Alert Thresholds
    OCCUPANCY_WARNING_THRESHOLD = 0.75  # 75% of capacity
    OCCUPANCY_DANGER_THRESHOLD = 0.90   # 90% of capacity
    LOITERING_TIME_SECONDS = 30  # seconds before loitering alert
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        os.makedirs(cls.OUTPUT_DIR, exist_ok=True)
