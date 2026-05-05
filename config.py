# ============================================================
#  config.py  –  Configuration for Object Detection & Guidance
# ============================================================

# ── YOLOv8 Model Settings ───────────────────────────────────
MODEL_NAME = "yolov8n.pt"          # Nano model (fast, lightweight)
CONFIDENCE_THRESHOLD = 0.40        # Minimum confidence to accept a detection

# ── Camera Settings ─────────────────────────────────────────
CAMERA_INDEX = 0                   # Default webcam
FRAME_WIDTH = 640                  # Capture width
FRAME_HEIGHT = 480                 # Capture height

# ── Screen Region Boundaries (fraction of frame width) ──────
LEFT_BOUNDARY = 0.35               # 0 %  – 35 % → Left region
RIGHT_BOUNDARY = 0.65              # 65 % – 100% → Right region
                                   # 35 % – 65 % → Center region

# ── Text-to-Speech Settings ────────────────────────────────
LANGUAGE = "english"               # Default language (Options: english, telugu, hindi, tamil, kannada, malayalam)
SPEAK_INTERVAL = 1.8               # Min seconds between guidance messages
TTS_RATE = 200                     # Speech speed (words per minute)

# ── Vosk Voice Recognition ─────────────────────────────────
VOSK_MODEL_PATH = r"vosk-model-small-en-us"

# ── Distance Estimation ────────────────────────────────────
FOCAL_LENGTH = 650                 # Approximate focal length (pixels)
MAX_DISTANCE = 5.0                 # Ignore objects farther than this (meters)
MIN_MOVE_CHANGE = 0.4              # Meters change to count as a new situation

# Real-world approximate widths (meters) for distance calculation
CLASS_SIZES = {
    "person": 0.5,   "bicycle": 0.4,  "car": 1.8,
    "motorcycle": 0.7, "bus": 2.5,    "truck": 2.2,
    "chair": 0.5,    "bench": 0.8,    "dog": 0.4,
    "cat": 0.3,      "traffic light": 0.3, "stop sign": 0.6,
    "fire hydrant": 0.4, "backpack": 0.4, "suitcase": 0.5,
    "dining table": 1.0, "potted plant": 0.3,
}

# ── PRIORITY DANGER ALGORITHM WEIGHTS ──
# 1 = Extreme Hazard (Heavy/Fast), 5 = Low Hazard
DANGER_WEIGHTS = {
    'car': 1, 'truck': 1, 'bus': 1,
    'motorcycle': 2, 'bicycle': 2,
    'person': 3,
    'dog': 4, 'cat': 4,
    'chair': 5, "bench": 5, "fire hydrant": 5,
    'default': 5
}


# ── Continuous Guidance Settings ────────────────────────────
CLEAR_PATH_MESSAGE = "Path clear ahead."

# ── Visual Overlay Colours (BGR for OpenCV) ─────────────────
COLOR_LEFT   = (0, 165, 255)       # Orange
COLOR_CENTER = (0, 0, 255)         # Red
COLOR_RIGHT  = (255, 200, 0)       # Cyan-blue
COLOR_SAFE   = (0, 255, 0)         # Green (guide lines)
COLOR_TEXT_BG = (30, 30, 30)       # Dark background for text
COLOR_WHITE  = (255, 255, 255)     # White text

# ── Priority Objects (COCO classes most relevant for navigation) ──
PRIORITY_OBJECTS = {
    "person", "car", "bicycle", "motorcycle", "bus", "truck",
    "chair", "bench", "dog", "cat", "horse", "cow",
    "traffic light", "stop sign", "fire hydrant",
    "dining table", "potted plant", "suitcase", "backpack",
}

# ── Emergency SOS (SMTP Email) ──────────────────────────────
# ── Emergency SOS (SMTP Email) ──────────────────────────────
SENDER_EMAIL = "c35389645@gmail.com"
SENDER_PASSWORD = "upac dwrl aenw onwk"   # An App Password from Google Security
RECEIVER_EMAIL = "tharunvip65@gmail.com"

