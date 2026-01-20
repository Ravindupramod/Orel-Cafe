"""
Video Processor - Process video files and RTSP streams with YOLOv26
"""
import cv2
import os
from datetime import datetime
import time
from models.detector import YOLOv8Detector
from processors.zone_manager import ZoneManager
from config import Config


class VideoProcessor:
    """
    Process video files with YOLOv8 detection and tracking
    
    Features:
    - Video file and RTSP stream support
    - Real-time person detection and tracking
    - Zone-based counting
    - Annotated video output
    - Analytics generation
    """
    
    def __init__(self, use_tracking=True):
        """
        Initialize video processor
        
        Args:
            use_tracking (bool): Enable object tracking
        """
        self.detector = YOLOv8Detector()
        self.zone_manager = ZoneManager()
        self.use_tracking = use_tracking
        
        # Statistics
        self.stats = {
            'total_frames': 0,
            'processed_frames': 0,
            'total_detections': 0,
            'processing_fps': 0,
            'start_time': None
        }
    
    def process_video(self, video_path, output_path=None, show_preview=False):
        """
        Process a video file with YOLOv8 detection
        
        Args:
            video_path (str): Path to input video
            output_path (str): Path for annotated output video
            show_preview (bool): Show live preview window
            
        Returns:
            dict: Processing results and analytics
        """
        print(f"\n{'='*60}")
        print(f"Processing Video: {os.path.basename(video_path)}")
        print(f"{'='*60}")
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video Info:")
        print(f"  Resolution: {width}x{height}")
        print(f"  FPS: {fps}")
        print(f"  Total Frames: {total_frames}")
        print(f"  Duration: {total_frames/fps:.1f}s")
        
        # Setup output video writer
        writer = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            print(f"  Output: {output_path}")
        
        # Processing loop
        self.stats['start_time'] = time.time()
        self.stats['total_frames'] = total_frames
        frame_count = 0
        
        print(f"\nProcessing with YOLOv8...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Skip frames for performance
            if frame_count % Config.FRAME_SKIP != 0:
                continue
            
            # Detect and track people
            if self.use_tracking:
                detections = self.detector.detect_with_tracking(frame, persist=True)
            else:
                detections = self.detector.detect_people(frame)
            
            self.stats['processed_frames'] += 1
            self.stats['total_detections'] += len(detections)
            
            # Update zones
            if self.zone_manager.zones:
                events = self.zone_manager.update_tracks_in_zones(detections)
            
            # Annotate frame
            annotated_frame = self._annotate_frame(frame, detections)
            
            # Write output
            if writer:
                writer.write(annotated_frame)
            
            # Show preview
            if show_preview:
                cv2.imshow('YOLOv26 Detection', annotated_frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            # Progress indicator
            if frame_count % 30 == 0:
                progress = (frame_count / total_frames) * 100
                print(f"  Progress: {progress:.1f}% | Detections: {len(detections)} people", end='\r')
        
        # Cleanup
        cap.release()
        if writer:
            writer.release()
        if show_preview:
            cv2.destroyAllWindows()
        
        # Calculate statistics
        elapsed_time = time.time() - self.stats['start_time']
        self.stats['processing_fps'] = self.stats['processed_frames'] / elapsed_time
        
        print(f"\n\n{'='*60}")
        print(f"Processing Complete!")
        print(f"{'='*60}")
        print(f"Processed Frames: {self.stats['processed_frames']}/{total_frames}")
        print(f"Total People Detected: {self.stats['total_detections']}")
        print(f"Processing Time: {elapsed_time:.1f}s")
        print(f"Processing FPS: {self.stats['processing_fps']:.1f}")
        
        # Get analytics
        analytics = self._generate_analytics()
        
        return {
            'status': 'success',
            'stats': self.stats,
            'analytics': analytics,
            'output_path': output_path
        }
    
    def _annotate_frame(self, frame, detections):
        """
        Annotate frame with bounding boxes and info
        
        Args:
            frame (numpy.ndarray): Input frame
            detections (list): List of detections
            
        Returns:
            numpy.ndarray: Annotated frame
        """
        annotated = frame.copy()
        
        # Draw zones first (background layer)
        for zone_id, zone_data in self.zone_manager.zones.items():
            vertices = zone_data['vertices'].astype(int)
            
            # Fill polygon with transparency
            overlay = annotated.copy()
            cv2.fillPoly(overlay, [vertices], (59, 130, 246, 50))  # Primary blue
            annotated = cv2.addWeighted(annotated, 0.8, overlay, 0.2, 0)
            
            # Draw polygon border
            cv2.polylines(annotated, [vertices], True, (59, 130, 246), 2)
            
            # Zone label
            cv2.putText(
                annotated,
                f"{zone_data['name']}: {zone_data['current_occupancy']}",
                tuple(vertices[0]),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )
        
        # Draw detections
        for det in detections:
            bbox = det['bbox']
            conf = det['confidence']
            track_id = det.get('track_id')
            
            x1, y1, x2, y2 = bbox
            
            # Choose color (blue for normal, red for anomaly - placeholder)
            color = (59, 130, 246)  # Primary blue
            
            # Draw bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Create label
            if track_id is not None:
                label = f"ID: {track_id} | {conf:.0%}"
            else:
                label = f"{conf:.0%}"
            
            # Label background
            (label_width, label_height), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
            )
            cv2.rectangle(
                annotated,
                (x1, y1 - label_height - 10),
                (x1 + label_width, y1),
                (0, 0, 0),
                -1
            )
            
            # Label text
            cv2.putText(
                annotated,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )
        
        # Draw info overlay
        info_text = [
            f"YOLOv8 Detection",
            f"People: {len(detections)}",
            f"FPS: {self.stats.get('processing_fps', 0):.1f}"
        ]
        
        y_offset = 30
        for text in info_text:
            cv2.putText(
                annotated,
                text,
                (10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )
            y_offset += 30
        
        return annotated
    
    def _generate_analytics(self):
        """Generate analytics summary"""
        analytics = {
            'timestamp': datetime.now().isoformat(),
            'detection_stats': {
                'total_detections': self.stats['total_detections'],
                'avg_detections_per_frame': self.stats['total_detections'] / max(self.stats['processed_frames'], 1)
            },
            'zones': self.zone_manager.get_zone_analytics(),
            'total_occupancy': self.zone_manager.get_total_occupancy()
        }
        
        return analytics


if __name__ == "__main__":
    # Test video processor
    processor = VideoProcessor(use_tracking=True)
    
    # Add a test zone (entire frame)
    processor.zone_manager.add_zone(
        zone_id='main_area',
        name='Main Area',
        vertices=[(100, 100), (1800, 100), (1800, 900), (100, 900)],
        capacity=50
    )
    
    print("\n✓ Video processor initialized")
    print("Ready to process videos from Data directory")
