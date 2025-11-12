# Quick Start Guide

## Installation (Windows/Mac/Linux)

### 1. Install Python
Download Python 3.8+ from https://www.python.org/downloads/

### 2. Clone/Download Project
```bash
git clone https://github.com/yourusername/video-shot-detector.git
cd video-shot-detector
```

### 3. Create Virtual Environment (Optional but Recommended)
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run Application
```bash
python video_shot_detector_final.py
```

## First Run

1. **Load a Video**
   - Click "Load Video"
   - Select any MP4, AVI, MOV, MKV, or FLV file
   - Tool will detect shots automatically

2. **View Results**
   - Shots appear in 2×2 grid
   - Each thumbnail shows a representative frame
   - Page counter shows current position

3. **Navigate**
   - Press **A/D** to switch between shots
   - Press **X** to view next page of frames
   - Press **C** to play current shot

4. **Mark Important Shots**
   - Press **Z** to mark/unmark current shot
   - Marked shots show green background

5. **Save**
   - Click "Save CSV"
   - File automatically named after video
   - Contains all shot data and marks

## Common Scenarios

### Scenario 1: First Time Analysis
```
1. Load Video
   → No CSV found
   → Detection runs automatically
   → View detected shots
   → Mark important ones
   → Save CSV
```

### Scenario 2: Continue Previous Analysis
```
1. Load Video
   → CSV found dialog appears
   → Choose "Yes"
   → Previous marks loaded instantly
   → Continue marking from where you left
   → Save when done
```

### Scenario 3: Start Fresh
```
1. Load Video (with existing CSV)
   → CSV found dialog appears
   → Choose "No"
   → New detection runs
   → Previous marks ignored
```

## Tips & Tricks

### Speed Up Detection
- Use lower resolution videos if possible
- Process in chunks if video is very long
- Close unnecessary applications

### Better Frame Visibility
- Adjust brightness slider during playback
- Zoom into frames by clicking them
- Use full-screen zoom window for detail

### Keyboard Power User
- Use **A/D** constantly to navigate
- Press **Z** quickly to mark batches
- Press **X** to preview frames
- Press **C** to verify with playback

### Working with Long Videos
- The tool automatically optimizes sampling
- Detection time increases linearly with duration
- Memory usage stays consistent
- No manual optimization needed

## File Organization

```
project/
├── video_shot_detector_final.py  # Main application
├── config.py                      # Configuration
├── requirements.txt               # Dependencies
├── README.md                      # Documentation
├── QUICKSTART.md                  # This file
└── videos/
    ├── project.mp4
    └── project.csv               # Auto-generated
```

## Troubleshooting

### "Module not found" Error
```bash
# Install missing module
pip install PyQt6
```

### Video Won't Open
- Check file format is supported
- Try with a different video
- Verify file is not corrupted

### Slow Performance
- Close other applications
- Use shorter video clips for testing
- Check system resources (CPU/RAM)

### CSV Won't Save
- Check folder has write permissions
- Ensure video folder is not read-only
- Free up disk space if needed

## Getting Help

1. Check README.md for detailed documentation
2. Review config.py for customization options
3. Check application status bar for error messages
4. Try different video formats if having issues

## Next Steps

- Try different video files
- Customize colors in config.py if needed
- Export marks to analyze in other tools
- Integrate with your workflow

---

**Happy analyzing!** 🎬
