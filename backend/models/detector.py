"""
YOLOv26 Detector Wrapper
Handles person detection using Ultralytics YOLOv26 model
"""
from ultralytics import YOLO
import numpy as np
from config import Config


class YOLOv8Detector:
    """
    Wrapper for YOLOv8 object detection model optimized for person detection.
    
    Features:
    - Proven stable performance
    - Optimized for CPU and GPU inference
    - Person class filtering
    - Integrated tracking support
    """
    
    def __init__(self, model_name=None, conf_threshold=None):
        """
        Initialize YOLOv8 detector
        
        Args:
            model_name (str): Model variant (yolov8n, yolov8s, yolov8m, yolov8l, yolov8x)
            conf_threshold (float): Confidence threshold for detections
        """
        self.model_name = model_name or Config.MODEL_NAME
        self.conf_threshold = conf_threshold or Config.CONFIDENCE_THRESHOLD
        
        print(f"Loading YOLOv8 model: {self.model_name}...")
        self.model = YOLO(self.model_name)
        print(f"✓ YOLOv8 model loaded successfully!")
        print(f"  - Model: {self.model_name}")
        print(f"  - Confidence threshold: {self.conf_threshold}")
    
    def detect_people(self, frame):
        """
        Detect people in a frame
        
        Args:
            frame (numpy.ndarray): Input frame (BGR image)
            
        Returns:
            list: List of detections, each containing:
                  - bbox: [x1, y1, x2, y2]
                  - confidence: float
                  - class_id: int (always 0 for person)
        """
        # Run YOLOv8 inference
        results = self.model(
            frame,
            conf=self.conf_threshold,
            classes=[Config.PERSON_CLASS_ID],  # Only detect persons
            verbose=False
        )
        
        detections = []
        
        # Process results (YOLOv26 returns end-to-end predictions)
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # Extract bounding box coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0].cpu().numpy())
                class_id = int(box.cls[0].cpu().numpy())
                
                detections.append({
                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                    'confidence': confidence,
                    'class_id': class_id,
                    'class_name': 'person'
                })
        
        return detections
    
    def detect_with_tracking(self, frame, persist=True):
        """
        Detect people with built-in ByteTrack tracking
        
        Args:
            frame (numpy.ndarray): Input frame
            persist (bool): Persist tracks across frames
            
        Returns:
            list: List of tracked detections with track IDs
        """
        # YOLOv8 has integrated tracking (BoT-SORT/ByteTrack)
        results = self.model.track(
            frame,
            conf=self.conf_threshold,
            classes=[Config.PERSON_CLASS_ID],
            persist=persist,
            verbose=False
        )
        
        tracked_detections = []
        
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0].cpu().numpy())
                class_id = int(box.cls[0].cpu().numpy())
                
                # Get track ID if available
                track_id = None
                if box.id is not None:
                    track_id = int(box.id[0].cpu().numpy())
                
                tracked_detections.append({
                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                    'confidence': confidence,
                    'class_id': class_id,
                    'class_name': 'person',
                    'track_id': track_id
                })
        
        return tracked_detections
    
    def get_bbox_center(self, bbox):
        """
        Calculate center point of bounding box
        
        Args:
            bbox (list): [x1, y1, x2, y2]
            
        Returns:
            tuple: (cx, cy)
        """
        x1, y1, x2, y2 = bbox
        cx = int((x1 + x2) / 2)
        cy = int((y1 + y2) / 2)
        return (cx, cy)
    
    def get_model_info(self):
        """Get model information"""
        return {
            'model_name': self.model_name,
            'version': 'YOLOv8',
            'confidence_threshold': self.conf_threshold,
            'features': [
                'Proven stable performance',
                'Optimized for real-time inference',
                'Robust person detection',
                'Integrated BoT-SORT/ByteTrack tracking',
                'GPU and CPU support'
            ]
        }


if __name__ == "__main__":
    # Test the detector
    import cv2
    
    detector = YOLOv8Detector()
    print("\n" + "="*50)
    print("YOLOv8 Detector Test")
    print("="*50)
    
    # Print model info
    info = detector.get_model_info()
    print(f"\nModel Information:")
    for key, value in info.items():
        if isinstance(value, list):
            print(f"  {key}:")
            for item in value:
                print(f"    - {item}")
        else:
            print(f"  {key}: {value}")
    
    print("\n✓ YOLOv8 detector initialized successfully!")
    print("Ready for video processing.")
