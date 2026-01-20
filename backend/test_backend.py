"""
Test Backend - Process videos with YOLOv26
"""
import os
import sys
import argparse
from datetime import datetime
from processors.video_processor import VideoProcessor
from models.detector import YOLOv8Detector
from config import Config


def test_model():
    """Test YOLOv26 model loading"""
    print("\n" + "="*60)
    print("YOLOv8 Model Test")
    print("="*60)
    
    detector = YOLOv8Detector()
    info = detector.get_model_info()
    
    print(f"\n✓ Model loaded successfully!")
    print(f"\nModel Information:")
    for key, value in info.items():
        if isinstance(value, list):
            print(f"  {key}:")
            for item in value:
                print(f"    - {item}")
        else:
            print(f"  {key}: {value}")
    
    return True


def process_video_file(video_path, show_preview=False):
    """
    Process a single video file
    
    Args:
        video_path (str): Path to video file
        show_preview (bool): Show live preview
    """
    if not os.path.exists(video_path):
        print(f"✗ Video file not found: {video_path}")
        return False
    
    # Create output directory
    Config.ensure_directories()
    
    # Generate output filename
    video_name = os.path.basename(video_path)
    name_without_ext = os.path.splitext(video_name)[0]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(
        Config.OUTPUT_DIR,
        f"{name_without_ext}_processed_{timestamp}.mp4"
    )
    
    # Initialize processor
    processor = VideoProcessor(use_tracking=True)
    
    # Add a default zone (customize as needed)
    processor.zone_manager.add_zone(
        zone_id='store_main',
        name='Store Main Area',
        vertices=[
            (200, 200),
            (1700, 200),
            (1700, 900),
            (200, 900)
        ],
        capacity=500,
        hysteresis=50
    )
    
    # Process video
    try:
        results = processor.process_video(
            video_path=video_path,
            output_path=output_path,
            show_preview=show_preview
        )
        
        # Print analytics
        analytics = results['analytics']
        print(f"\n📊 Analytics Summary:")
        print(f"  Total Occupancy: {analytics['total_occupancy']}")
        print(f"  Avg Detections/Frame: {analytics['detection_stats']['avg_detections_per_frame']:.2f}")
        
        if analytics['zones']:
            print(f"\n  Zone Analytics:")
            for zone_id, zone_data in analytics['zones'].items():
                print(f"    {zone_data['name']}:")
                print(f"      Occupancy: {zone_data['occupancy']}/{zone_data['capacity']}")
                print(f"      Entries: {zone_data['entry_count']}")
                print(f"      Exits: {zone_data['exit_count']}")
                print(f"      Status: {zone_data['status'].upper()}")
        
        print(f"\n✓ Processing complete!")
        print(f"📹 Output saved to: {output_path}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error processing video: {e}")
        import traceback
        traceback.print_exc()
        return False


def process_all_videos():
    """Process all videos in the Data directory"""
    print("\n" + "="*60)
    print("Processing All Videos in Data Directory")
    print("="*60)
    
    if not os.path.exists(Config.DATA_DIR):
        print(f"✗ Data directory not found: {Config.DATA_DIR}")
        return False
    
    # Find all video files
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv']
    video_files = [
        os.path.join(Config.DATA_DIR, f)
        for f in os.listdir(Config.DATA_DIR)
        if os.path.splitext(f)[1].lower() in video_extensions
    ]
    
    if not video_files:
        print(f"✗ No video files found in {Config.DATA_DIR}")
        return False
    
    print(f"\nFound {len(video_files)} video(s):")
    for vf in video_files:
        print(f"  - {os.path.basename(vf)}")
    
    # Process each video
    success_count = 0
    for i, video_path in enumerate(video_files, 1):
        print(f"\n{'='*60}")
        print(f"Video {i}/{len(video_files)}")
        print(f"{'='*60}")
        
        if process_video_file(video_path, show_preview=False):
            success_count += 1
    
    # Summary
    print(f"\n{'='*60}")
    print(f"Batch Processing Complete")
    print(f"{'='*60}")
    print(f"✓ Successfully processed: {success_count}/{len(video_files)}")
    print(f"✗ Failed: {len(video_files) - success_count}/{len(video_files)}")
    
    return success_count == len(video_files)


def main():
    parser = argparse.ArgumentParser(description='Test Video Analytics Backend with YOLOv26')
    parser.add_argument('--test-model', action='store_true', help='Test YOLOv26 model loading')
    parser.add_argument('--video', type=str, help='Process a specific video file')
    parser.add_argument('--all', action='store_true', help='Process all videos in Data directory')
    parser.add_argument('--preview', action='store_true', help='Show live preview window')
    
    args = parser.parse_args()
    
    # If no arguments, show help
    if len(sys.argv) == 1:
        parser.print_help()
        print("\n" + "="*60)
        print("Quick Start Examples:")
        print("="*60)
        print(f"  Test model:          python test_backend.py --test-model")
        print(f"  Process one video:   python test_backend.py --video \"{Config.DATA_DIR}\\shop_1.mp4\"")
        print(f"  Process all videos:  python test_backend.py --all")
        print(f"  With live preview:   python test_backend.py --all --preview")
        return
    
    # Test model
    if args.test_model:
        test_model()
        return
    
    # Process specific video
    if args.video:
        process_video_file(args.video, show_preview=args.preview)
        return
    
    # Process all videos
    if args.all:
        process_all_videos()
        return


if __name__ == "__main__":
    main()
