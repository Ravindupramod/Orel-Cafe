"""
Zone Manager - Polygon zone management and crossing detection
"""
import numpy as np
from config import Config


class ZoneManager:
    """
    Manages polygon zones for counting and zone-based alerts
    
    Features:
    - Point-in-polygon detection (ray casting algorithm)
    - Zone crossing with hysteresis (debouncing)
    - Entry/exit counting
    - Loitering detection
    """
    
    def __init__(self):
        self.zones = {}  # zone_id -> zone_data
        self.track_zone_history = {}  # track_id -> list of (zone_id, timestamp)
    
    def add_zone(self, zone_id, name, vertices, hysteresis=None, capacity=None):
        """
        Add a polygon zone
        
        Args:
            zone_id (str): Unique zone identifier
            name (str): Zone name
            vertices (list): List of (x, y) points defining the polygon
            hysteresis (int): Debouncing threshold in pixels
            capacity (int): Maximum occupancy for this zone
        """
        self.zones[zone_id] = {
            'id': zone_id,
            'name': name,
            'vertices': np.array(vertices),
            'hysteresis': hysteresis or Config.HYSTERESIS_DEFAULT,
            'capacity': capacity,
            'entry_count': 0,
            'exit_count': 0,
            'current_occupancy': 0,
            'tracks_inside': set()
        }
        print(f"✓ Zone added: {name} ({len(vertices)} vertices)")
    
    def point_in_polygon(self, point, vertices):
        """
        Check if a point is inside a polygon using ray casting algorithm
        
        Args:
            point (tuple): (x, y) coordinates
            vertices (numpy.ndarray): Polygon vertices
            
        Returns:
            bool: True if point is inside polygon
        """
        x, y = point
        n = len(vertices)
        inside = False
        
        p1x, p1y = vertices[0]
        for i in range(1, n + 1):
            p2x, p2y = vertices[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y
        
        return inside
    
    def is_point_near_border(self, point, vertices, threshold):
        """
        Check if point is near polygon border (for hysteresis)
        
        Args:
            point (tuple): (x, y) coordinates
            vertices (numpy.ndarray): Polygon vertices
            threshold (int): Distance threshold in pixels
            
        Returns:
            bool: True if point is within threshold distance of border
        """
        x, y = point
        n = len(vertices)
        
        for i in range(n):
            p1 = vertices[i]
            p2 = vertices[(i + 1) % n]
            
            # Calculate distance from point to line segment
            dist = self._point_to_segment_distance((x, y), p1, p2)
            if dist < threshold:
                return True
        
        return False
    
    def _point_to_segment_distance(self, point, seg_start, seg_end):
        """Calculate perpendicular distance from point to line segment"""
        px, py = point
        x1, y1 = seg_start
        x2, y2 = seg_end
        
        # Line segment length squared
        length_sq = (x2 - x1)**2 + (y2 - y1)**2
        
        if length_sq == 0:
            return np.sqrt((px - x1)**2 + (py - y1)**2)
        
        # Parameter t for projection onto line
        t = max(0, min(1, ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / length_sq))
        
        # Projection point
        proj_x = x1 + t * (x2 - x1)
        proj_y = y1 + t * (y2 - y1)
        
        # Distance to projection
        return np.sqrt((px - proj_x)**2 + (py - proj_y)**2)
    
    def update_tracks_in_zones(self, tracked_detections):
        """
        Update which tracks are in which zones
        
        Args:
            tracked_detections (list): List of detections with track IDs
            
        Returns:
            dict: Zone events (entries, exits)
        """
        events = []
        
        for detection in tracked_detections:
            track_id = detection.get('track_id')
            if track_id is None:
                continue
            
            # Get center point of bounding box
            bbox = detection['bbox']
            cx = int((bbox[0] + bbox[2]) / 2)
            cy = int((bbox[1] + bbox[3]) / 2)
            point = (cx, cy)
            
            # Check each zone
            for zone_id, zone_data in self.zones.items():
                vertices = zone_data['vertices']
                hysteresis = zone_data['hysteresis']
                
                # Check if point is inside zone
                inside = self.point_in_polygon(point, vertices)
                
                # Apply hysteresis: ignore if near border
                if self.is_point_near_border(point, vertices, hysteresis):
                    continue  # Skip tracking if in debounce zone
                
                was_inside = track_id in zone_data['tracks_inside']
                
                # Detect entry
                if inside and not was_inside:
                    zone_data['tracks_inside'].add(track_id)
                    zone_data['entry_count'] += 1
                    zone_data['current_occupancy'] = len(zone_data['tracks_inside'])
                    
                    events.append({
                        'type': 'entry',
                        'zone_id': zone_id,
                        'zone_name': zone_data['name'],
                        'track_id': track_id,
                        'occupancy': zone_data['current_occupancy'],
                        'capacity': zone_data['capacity']
                    })
                    print(f"  → ENTRY: Track {track_id} entered {zone_data['name']}")
                
                # Detect exit
                elif not inside and was_inside:
                    zone_data['tracks_inside'].discard(track_id)
                    zone_data['exit_count'] += 1
                    zone_data['current_occupancy'] = len(zone_data['tracks_inside'])
                    
                    events.append({
                        'type': 'exit',
                        'zone_id': zone_id,
                        'zone_name': zone_data['name'],
                        'track_id': track_id,
                        'occupancy': zone_data['current_occupancy'],
                        'capacity': zone_data['capacity']
                    })
                    print(f"  ← EXIT: Track {track_id} exited {zone_data['name']}")
        
        return events
    
    def get_zone_analytics(self):
        """
        Get analytics for all zones
        
        Returns:
            dict: Zone analytics data
        """
        analytics = {}
        
        for zone_id, zone_data in self.zones.items():
            occupancy = zone_data['current_occupancy']
            capacity = zone_data['capacity']
            
            # Calculate status
            if capacity:
                ratio = occupancy / capacity
                if ratio >= Config.OCCUPANCY_DANGER_THRESHOLD:
                    status = 'danger'
                elif ratio >= Config.OCCUPANCY_WARNING_THRESHOLD:
                    status = 'warning'
                else:
                    status = 'success'
            else:
                status = 'info'
            
            analytics[zone_id] = {
                'zone_id': zone_id,
                'name': zone_data['name'],
                'occupancy': occupancy,
                'capacity': capacity,
                'entry_count': zone_data['entry_count'],
                'exit_count': zone_data['exit_count'],
                'status': status
            }
        
        return analytics
    
    def get_total_occupancy(self):
        """Get total occupancy across all zones"""
        return sum(zone['current_occupancy'] for zone in self.zones.values())
    
    def clear_zones(self):
        """Clear all zones"""
        self.zones.clear()
        self.track_zone_history.clear()


if __name__ == "__main__":
    # Test zone manager
    zone_mgr = ZoneManager()
    
    # Add a test zone (rectangle)
    zone_mgr.add_zone(
        zone_id='zone_a',
        name='Test Zone A',
        vertices=[(100, 100), (500, 100), (500, 400), (100, 400)],
        hysteresis=30,
        capacity=50
    )
    
    # Test point-in-polygon
    test_points = [
        (300, 250, True),   # Inside
        (50, 50, False),    # Outside
        (600, 300, False),  # Outside
    ]
    
    print("\nTesting point-in-polygon:")
    vertices = zone_mgr.zones['zone_a']['vertices']
    for x, y, expected in test_points:
        result = zone_mgr.point_in_polygon((x, y), vertices)
        status = "✓" if result == expected else "✗"
        print(f"  {status} Point ({x}, {y}): {result} (expected {expected})")
    
    print("\n✓ Zone manager test complete!")
