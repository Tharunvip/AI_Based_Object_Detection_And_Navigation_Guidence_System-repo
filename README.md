# AI-Based Object Detection & Navigation Guidance System for Visually Impaired People

A real-time assistive navigation system that uses **YOLOv8 object detection**, **OpenCV**, and **Text-to-Speech** to help visually impaired individuals navigate safely by detecting obstacles and providing audio guidance.

---

## Features

- **Real-time object detection** using YOLOv8 (80+ COCO categories)
- **Screen region division** – Left / Centre / Right zones (35 % / 65 %)
- **Percentage-based positioning** for precise guidance
- **Voice navigation instructions** via Text-to-Speech
- **Priority object ranking** – warns about the most dangerous obstacle first
- **Non-blocking audio** – TTS runs in a background thread

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core language |
| YOLOv8 (ultralytics) | Object detection with COCO pre-trained weights |
| OpenCV | Camera capture & image processing |
| pyttsx3 | Offline text-to-speech engine |
| NumPy | Array operations |

---

## Project Structure

```
├── main.py          # Entry point – camera, detection, display
├── guidance.py      # Navigation instruction logic
├── audio.py         # Threaded text-to-speech engine
├── config.py        # All tuneable settings
├── requirements.txt # Python dependencies
└── README.md        # This file
```

---

## Setup & Installation

```bash
# 1. Clone / download the project
cd "objection detection for blink people and guidence"

# 2. (Recommended) Create a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt
```

> **Note:** The YOLOv8 model weights (`yolov8n.pt`) are downloaded automatically on the first run.

---

## Usage

### Webcam (default)

```bash
python main.py
```

### Video file

```bash
python main.py path/to/video.mp4
```

### Controls

| Key | Action |
|---|---|
| `q` | Quit the application |

---

## How It Works

### 1. Screen Region Division

The camera frame is divided into **three vertical zones**:

```
 0 %            35 %            65 %           100 %
  |--- LEFT ---|--- CENTER ---|--- RIGHT ---|
```

### 2. Navigation Logic

| Object Position | Voice Instruction |
|---|---|
| Left (0 – 35 %) | *"\<object\> detected on your left. Move right."* |
| Centre (35 – 65 %) | *"\<object\> ahead! Please stop or move slightly left/right."* |
| Right (65 – 100 %) | *"\<object\> detected on your right. Move left."* |

### 3. Priority Ranking

When multiple objects are detected, the system warns about the **most dangerous** one first (priority COCO classes like person, car, bus, etc., ranked by proximity).

---

## Configuration

Edit `config.py` to adjust:

| Parameter | Default | Description |
|---|---|---|
| `MODEL_NAME` | `yolov8n.pt` | YOLOv8 model variant |
| `CONFIDENCE_THRESHOLD` | `0.45` | Min detection confidence |
| `LEFT_BOUNDARY` | `0.35` | Left region boundary |
| `RIGHT_BOUNDARY` | `0.65` | Right region boundary |
| `TTS_COOLDOWN_SECONDS` | `3` | Seconds between repeat alerts |
| `TTS_RATE` | `160` | Speech speed (WPM) |
| `CAMERA_INDEX` | `0` | Webcam device index |

---

## Dataset

This project uses the **COCO (Common Objects in Context)** dataset through YOLOv8's pre-trained weights. The COCO dataset includes:

- **330,000+** images
- **80+** object categories
- Objects relevant to navigation: person, car, bicycle, motorcycle, bus, truck, chair, traffic light, stop sign, and more

---

## License

This project is for educational and research purposes.
