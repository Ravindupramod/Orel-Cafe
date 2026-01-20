# Orel Cafe - Enterprise Video Analytics Platform

> AI-powered surveillance and analytics system with YOLOv8 object detection and elegant dark-mode UI

[![YOLOv8](https://img.shields.io/badge/YOLO-v8-blue.svg)](https://github.com/ultralytics/ultralytics)
[![Python](https://img.shields.io/badge/Python-3.10-green.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 Overview

Complete enterprise video analytics platform featuring:
- **YOLOv8 Object Detection** - Real-time people detection and tracking
- **Zone-Based Analytics** - Polygon zones with entry/exit counting
- **Dark Mode UI** - WCAG 2.1 AA compliant design system
- **Real-Time Dashboard** - Live occupancy, heatmaps, and alerts

## 📦 Components

### 1. Design System (Frontend)
Professional dark-mode UI with enterprise aesthetics. Located in `design-system/`.

**Features:**
- Dark mode optimized (`#0B0E14` base color)
- WCAG 2.1 AA accessibility compliant
- Responsive (mobile → video wall)
- Interactive zone drawing tool
- Component library with 8+ reusable components

**Quick Start:**
```bash
cd design-system
python -m http.server 3000
# Open http://localhost:3000
```

### 2. Backend (Python + YOLOv8)
Real-time video analytics engine. Located in `backend/`.

**Features:**
- YOLOv8 people detection (6.2MB nano model)
- Object tracking with unique IDs
- Polygon zone management with hysteresis
- Entry/exit counting
- Video annotation and export

**Quick Start:**
```bash
cd backend
pip install -r requirements.txt
python test_backend.py --test-model
```

## 🚀 Installation

### Prerequisites
- Python 3.10+
- pip package manager
- Git

### Setup

```bash
# Clone repository
git clone https://github.com/Ravindupramod/Orel-Cafe.git
cd Orel-Cafe

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Test installation
python test_backend.py --test-model
```

## 🎬 Usage

### Process Videos

```bash
cd backend

# Process single video
python test_backend.py --video "..\Data\shop_1.mp4"

# Process all videos in Data folder
python test_backend.py --all

# With live preview window
python test_backend.py --all --preview
```

### View Design System

```bash
cd design-system
python -m http.server 3000
```

Then open:
- **Dashboard**: http://localhost:3000/index.html
- **Components**: http://localhost:3000/components.html
- **Zone Drawing**: http://localhost:3000/zone-drawing.html

## 📊 Example Output

**Test Results** (shop_1.mp4):
- ✅ 3,290 people detected
- ✅ 9 people in zone
- ✅ 14 entries / 5 exits tracked
- ✅ 8.7 FPS processing speed
- ✅ Annotated video with bounding boxes

**Output:**
- Annotated MP4 video
- JSON analytics report
- Zone occupancy data
- Entry/exit event log

## 🎨 Design System

### Color Palette
```css
--color-bg-canvas: #0B0E14    /* Deep obsidian blue */
--color-primary: #3B82F6       /* Cyber blue */
--color-danger: #EF4444        /* Alert red */
--color-success: #10B981       /* Success green */
```

### Typography
- **Primary**: Inter (UI elements)
- **Data**: JetBrains Mono (timestamps, IDs)

### Components
- Video Card (16:9 with overlays)
- Data Widget (occupancy display)
- Timeline (playback scrubber)
- Alert System (notifications)
- Zone Drawing Tool

## 🔧 Configuration

Edit `backend/config.py`:

```python
# Model Selection
MODEL_NAME = "yolov8n.pt"  # Options: yolov8n, yolov8s, yolov8m, yolov8l, yolov8x

# Performance
CONFIDENCE_THRESHOLD = 0.5
FRAME_SKIP = 2  # Process every Nth frame

# Zone Settings
HYSTERESIS_DEFAULT = 50  # Debouncing threshold (pixels)
```

## 📁 Project Structure

```
Orel-Cafe/
├── design-system/          # Frontend UI
│   ├── index.html
│   ├── components.html
│   ├── zone-drawing.html
│   ├── styles.css
│   └── README.md
│
├── backend/                # Python backend
│   ├── models/
│   │   └── detector.py    # YOLOv8 wrapper
│   ├── processors/
│   │   ├── video_processor.py
│   │   └── zone_manager.py
│   ├── output/            # Processed videos
│   ├── config.py
│   ├── test_backend.py
│   ├── requirements.txt
│   └── README.md
│
└── Data/                   # Input videos
    ├── shop_1.mp4
    └── current.mp4
```

## 🧪 Testing

```bash
# Test YOLOv8 model
python backend/test_backend.py --test-model

# Process test video
python backend/test_backend.py --video "Data/shop_1.mp4"

# Run all tests
python backend/test_backend.py --all
```

## 🛠️ Tech Stack

**Backend:**
- Python 3.10
- Ultralytics YOLOv8
- OpenCV
- Flask (planned)
- NumPy

**Frontend:**
- HTML5/CSS3/JavaScript
- Google Fonts (Inter, JetBrains Mono)
- Vanilla JS (no frameworks)

## 📈 Performance

**YOLOv8n on CPU:**
- Processing: 8.7 FPS
- Model Size: 6.2 MB
- Latency: ~115ms per frame
- Accuracy: ~85% (person detection)

**Optimization:**
- Frame skipping for real-time processing
- Polygon zone caching
- Efficient tracking algorithms

## 🔮 Future Enhancements

- [ ] Flask REST API
- [ ] WebSocket for live updates
- [ ] RTSP stream support
- [ ] Multi-camera synchronization
- [ ] Heatmap generation
- [ ] PostgreSQL database
- [ ] User authentication
- [ ] Alert management system

## 📝 License

MIT License - see LICENSE file for details

## 👤 Author

**Ravindu Pramod**
- GitHub: [@Ravindupramod](https://github.com/Ravindupramod)

## 🙏 Acknowledgments

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- Design inspired by Palantir and Datadog

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Contact: [Your Email]

---

**Built with ❤️ for enterprise surveillance and analytics**
