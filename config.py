"""
Configuration module for Video Shot Detector
"""

# Application Settings
APP_NAME = "Video Shot Detector & Frame Viewer"
APP_VERSION = "1.0.0"
WINDOW_WIDTH = 1920
WINDOW_HEIGHT = 1080

# Detection Settings
SCENE_DETECTION_THRESHOLD = 27.0  # ContentDetector threshold
MIN_SHOT_LENGTH = 0.5  # Minimum shot length in seconds

# Display Settings
GRID_COLS = 2
GRID_ROWS = 2
FRAMES_PER_PAGE = GRID_COLS * GRID_ROWS

# Color Scheme (Dark Mode)
COLORS = {
    "background": "#1e1e1e",
    "surface": "#252525",
    "foreground": "#e0e0e0",
    "primary": "#0d7377",
    "primary_bright": "#14a085",
    "success": "#2a9d4f",
    "error": "#ff6b6b",
    "warning": "#ffa500",
    "marked": "#1b5e20",
    "border": "#3d3d3d",
    "button_default": "#2d2d2d",
    "button_hover": "#3d3d3d",
}

# Video Player Settings
PLAYER_WIDTH = 1000
PLAYER_HEIGHT = 600
SPEED_MIN = 0.25
SPEED_MAX = 2.0
BRIGHTNESS_MIN = -100
BRIGHTNESS_MAX = 100

# Frame Sampling Configuration
FRAME_SAMPLING = {
    50: 5,
    100: 10,
    300: 15,
    500: 25,
    1000: 40,
    2000: 50,
    5000: 80,
    10000: 120,
    float('inf'): 200,
}

# File Settings
SUPPORTED_FORMATS = ['mp4', 'avi', 'mov', 'mkv', 'flv', 'webm', 'wmv']
CSV_DELIMITER = ','
CSV_ENCODING = 'utf-8'

# UI Settings
STATUS_MESSAGE_TIMEOUT = 3000  # milliseconds
PROGRESS_BAR_HEIGHT = 3  # pixels
NAV_BAR_HEIGHT = 50  # pixels
NAV_PANEL_HEIGHT = 40  # pixels
INFO_BAR_HEIGHT = 50  # pixels

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = "video_detector.log"

# Performance
MAX_THUMBNAIL_CACHE = 1000  # Maximum cached thumbnails in memory
THREAD_POOL_SIZE = 4
