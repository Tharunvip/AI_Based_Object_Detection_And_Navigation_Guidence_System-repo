# ============================================================
#  main.py  –  Real-Time Object Detection & Navigation Guidance
#              with Vosk Voice Commands & Language Switching
# ============================================================
"""
Entry point for the AI-Based Object Detection and Navigation
Guidance System for Visually Impaired People.

Voice Commands (via Vosk):
    "open camera"     → Turn on the webcam
    "start guiding"   → Begin obstacle detection & audio guidance
    "stop camera"     → Pause guidance (camera stays on)
    "close camera"    → Shut down the application
    "language telugu" → Switch guidance to Telugu (or hindi, tamil, etc.)

Keyboard:
    q                 → Quit the application

Usage:
    python main.py              # voice-controlled mode
    python main.py --no-voice   # skip voice commands, start immediately
"""

import sys
import time
import threading
import queue
import cv2
import numpy as np
from ultralytics import YOLO

from config import (
    MODEL_NAME,
    CONFIDENCE_THRESHOLD,
    CAMERA_INDEX,
    FRAME_WIDTH,
    FRAME_HEIGHT,
    LEFT_BOUNDARY,
    RIGHT_BOUNDARY,
    MAX_DISTANCE,
    VOSK_MODEL_PATH,
    LANGUAGE,
    COLOR_LEFT,
    COLOR_CENTER,
    COLOR_RIGHT,
    COLOR_SAFE,
    COLOR_TEXT_BG,
    COLOR_WHITE,
)
from guidance import classify_region, calculate_distance, generate_instruction
from audio import AudioGuidance
from emergency import send_emergency_sos  # <--- NEW
from languages import TRANSLATIONS


# ── Command queue shared between voice listener and main loop ─
command_queue: queue.Queue = queue.Queue()


# ════════════════════════════════════════════════════════════
#  VOSK VOICE COMMAND LISTENER
# ════════════════════════════════════════════════════════════

def voice_command_listener():
    """
    Background thread: listens to the microphone via Vosk and
    pushes recognised commands into *command_queue*.
    """
    try:
        import sounddevice as sd
        from vosk import Model, KaldiRecognizer
        from pathlib import Path
    except ImportError as e:
        print(f"[WARN] Voice control unavailable ({e}). Install vosk & sounddevice.")
        return

    model_path = Path(VOSK_MODEL_PATH)
    if not model_path.exists():
        print(f"[WARN] Vosk model not found at: {VOSK_MODEL_PATH}")
        print("       Voice commands disabled. Download a model from:")
        print("       https://alphacephei.com/vosk/models")
        return

    try:
        vosk_model = Model(str(model_path))
        print(f"[INFO] Vosk model loaded: {VOSK_MODEL_PATH}")
    except Exception as e:
        print(f"[WARN] Vosk model load error: {e}")
        return

    device_info = sd.query_devices(sd.default.device[0], "input")
    samplerate = int(device_info["default_samplerate"])
    recognizer = KaldiRecognizer(vosk_model, samplerate)

    def callback(indata, frames, time_info, status):
        if status:
            print(f"[SD] {status}")
        if recognizer.AcceptWaveform(bytes(indata)):
            result = recognizer.Result().lower()
            print(f"[MIC] Heard: {result}")
            
            # Camera & Guidance Controls
            if "one" in result or " 1 " in result or result == "1":
                command_queue.put({"type": "control", "cmd": "open_camera"})
            elif "two" in result or " 2 " in result or result == "2":
                command_queue.put({"type": "control", "cmd": "close_camera"})
            
            # Language Switching
            elif "three" in result or " 3 " in result or result == "3":
                command_queue.put({"type": "language", "cmd": "telugu"})
            elif "four" in result or " 4 " in result or result == "4":
                command_queue.put({"type": "language", "cmd": "hindi"})
            elif "five" in result or " 5 " in result or result == "5":
                command_queue.put({"type": "language", "cmd": "english"})
            elif "six" in result or " 6 " in result or result == "6":
                command_queue.put({"type": "language", "cmd": "tamil"})
            elif "seven" in result or " 7 " in result or result == "7":
                command_queue.put({"type": "language", "cmd": "kannada"})
            elif "eight" in result or " 8 " in result or result == "8":
                command_queue.put({"type": "language", "cmd": "malayalam"})

            # Emergency SOS
            elif "nine" in result or " 9 " in result or result == "9":
                command_queue.put({"type": "control", "cmd": "send_sos"})

    with sd.RawInputStream(
        samplerate=samplerate,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=callback,
    ):
        print("[INFO] Listening for numeric commands:")
        print("       1 -> Start camera & guidance")
        print("       2 -> Close system")
        print("       3-8 -> Pick language (3=Telugu, 4=Hindi, 5=English, 6=Tamil, 7=Kannada, 8=Malayalam)")
        print("       9 -> SEND EMERGENCY SOS SMS")
        while True:
            time.sleep(0.1)


# ════════════════════════════════════════════════════════════
#  DRAWING HELPERS
# ════════════════════════════════════════════════════════════

def draw_region_lines(frame: np.ndarray) -> None:
    """Draw vertical guide-lines showing the three navigation regions."""
    h, w = frame.shape[:2]
    left_x = int(w * LEFT_BOUNDARY)
    right_x = int(w * RIGHT_BOUNDARY)

    cv2.line(frame, (left_x, 0), (left_x, h), COLOR_SAFE, 2)
    cv2.line(frame, (right_x, 0), (right_x, h), COLOR_SAFE, 2)

    cv2.putText(frame, "LEFT", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLOR_LEFT, 2)
    cv2.putText(frame, "CENTER", (left_x + 10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLOR_CENTER, 2)
    cv2.putText(frame, "RIGHT", (right_x + 10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLOR_RIGHT, 2)


def region_color(region: str) -> tuple:
    """Return BGR colour for a given region name."""
    return {
        "left": COLOR_LEFT,
        "front": COLOR_CENTER,
        "right": COLOR_RIGHT,
    }.get(region, COLOR_CENTER)


def draw_detection(frame, box, label, region):
    """Draw a bounding box and label on the frame."""
    x1, y1, x2, y2 = map(int, box)
    color = region_color(region)

    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

    (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
    cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 6, y1), COLOR_TEXT_BG, -1)
    cv2.putText(frame, label, (x1 + 3, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, COLOR_WHITE, 1)


def draw_instruction_bar(frame, text, is_clear: bool = False):
    """Draw a semi-transparent bar at the bottom with guidance text."""
    h, w = frame.shape[:2]
    overlay = frame.copy()
    bar_color = (0, 100, 0) if is_clear else COLOR_TEXT_BG
    text_color = (0, 255, 0) if is_clear else (0, 255, 255)
    cv2.rectangle(overlay, (0, h - 50), (w, h), bar_color, -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
    cv2.putText(frame, text, (15, h - 15),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, text_color, 2)


def draw_status_badge(frame, guidance_on: bool, obstacle_count: int, current_lang: str):
    """Draw a status badge in the top-right corner."""
    h, w = frame.shape[:2]
    if not guidance_on:
        label, color = "GUIDANCE OFF", (80, 80, 80)
    elif obstacle_count == 0:
        label, color = "CLEAR", (0, 200, 0)
    else:
        label = f"{obstacle_count} OBSTACLE{'S' if obstacle_count > 1 else ''}"
        color = (0, 0, 255)
        
    label = f"{label} | LANG: {current_lang.upper()}"

    (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
    x = w - tw - 20
    cv2.rectangle(frame, (x - 8, 8), (w - 8, th + 22), color, -1)
    cv2.putText(frame, label, (x, th + 16),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLOR_WHITE, 2)


# ── Language Code Mapping ───────────────────────────────────
LANG_CODES = {
    "english": "en",
    "telugu": "te",
    "hindi": "hi",
    "tamil": "ta",
    "kannada": "kn",
    "malayalam": "ml"
}

# ════════════════════════════════════════════════════════════
#  MAIN LOOP
# ════════════════════════════════════════════════════════════

def main():
    no_voice = "--no-voice" in sys.argv

    # --- Load YOLOv8 model ---
    print(f"[INFO] Loading YOLOv8 model: {MODEL_NAME} ...")
    model = YOLO(MODEL_NAME)

    # --- Initialise audio ---
    audio = AudioGuidance()
    current_language = LANGUAGE

    # --- Voice commands ---
    if no_voice:
        camera_on = True
        guidance_on = True
        print("[INFO] Voice commands skipped (--no-voice).")
        print("[INFO] Camera and guidance started automatically.")
    else:
        camera_on = False
        guidance_on = False
        listener = threading.Thread(target=voice_command_listener, daemon=True)
        listener.start()

    cap = None

    try:
        while True:
            # ── Handle voice / keyboard commands ───────────
            try:
                cmd_obj = command_queue.get_nowait()
            except queue.Empty:
                cmd_obj = None

            if cmd_obj:
                cmd_type = cmd_obj["type"]
                cmd_val = cmd_obj["cmd"]
                
                if cmd_type == "language":
                    if cmd_val != current_language:
                        current_language = cmd_val
                        audio.speak(f"Language changed to {current_language}", "en")
                        print(f"[INFO] Language switched to: {current_language}")
                        
                elif cmd_type == "control":
                    if cmd_val == "open_camera":
                        if not camera_on:
                            cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
                            cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
                            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
                            camera_on = True
                        if not guidance_on:
                            guidance_on = True
                        audio.speak("Camera and guidance started.", "en")
                        print("[INFO] System running via voice command.")

                    elif cmd_val == "end_guidance":
                        if guidance_on:
                            guidance_on = False
                            audio.speak("Guidance ended.", "en")
                            print("[INFO] Guidance ended via voice command. Camera still on.")

                    elif cmd_val == "send_sos":
                        audio.speak("Emergency SOS initiated. Locating device.", "en")
                        success = send_emergency_sos()
                        if success:
                            audio.speak("Emergency message sent successfully.", "en")
                        else:
                            audio.speak("Failed to send emergency message. Check connection.", "en")

                    elif cmd_val == "close_camera":
                        audio.speak("Camera turned off. Application closed.", "en")
                        print("[INFO] Closing via voice command.")
                        time.sleep(1.5)
                        break

            # ── Camera loop ────────────────────────────────
            if camera_on:
                # Open camera if not yet (--no-voice mode)
                if cap is None:
                    cap = cv2.VideoCapture(CAMERA_INDEX)
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

                ret, frame = cap.read()
                if not ret:
                    print("[INFO] End of video stream.")
                    break

                h, w = frame.shape[:2]
                obstacles = []

                if guidance_on:
                    # ── YOLOv8 inference ───────────────────
                    results = model(frame, conf=CONFIDENCE_THRESHOLD, verbose=False)

                    for result in results:
                        if result.boxes is not None:
                            for box in result.boxes:
                                cls_id = int(box.cls[0])
                                label = model.names[cls_id]

                                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                                conf = float(box.conf[0])
                                bbox_width = x2 - x1
                                bbox_center_x = (x1 + x2) / 2
                                cx_ratio = bbox_center_x / w

                                position = classify_region(cx_ratio)

                                # Distance (metres)
                                distance = calculate_distance(label, bbox_width)

                                if distance is not None and distance <= MAX_DISTANCE:
                                    obstacles.append({
                                        "label": label,
                                        "distance": distance,
                                        "position": position,
                                    })

                                    tag = f"{label} {conf:.0%} {distance:.1f}m [{position.upper()}]"
                                    draw_detection(frame, (x1, y1, x2, y2), tag, position)
                                else:
                                    # Draw but don't add to guidance
                                    tag = f"{label} {conf:.0%} [{position.upper()}]"
                                    draw_detection(frame, (x1, y1, x2, y2), tag, position)

                    # ── Navigation guidance ────────────────
                    msg = generate_instruction(obstacles, current_language)
                    if msg:
                        audio.speak(msg, LANG_CODES[current_language])
                        is_clear = len(obstacles) == 0
                        draw_instruction_bar(frame, msg, is_clear)
                    else:
                        # No new message (situation unchanged)
                        status_text = f"Guidance ON | {len(obstacles)} obstacle(s) | {current_language.upper()}"
                        draw_instruction_bar(frame, status_text, len(obstacles) == 0)

                else:
                    draw_instruction_bar(frame, f"Guidance OFF — say 'start guiding' ({current_language.upper()})")

                draw_region_lines(frame)
                draw_status_badge(frame, guidance_on, len(obstacles), current_language)

                cv2.imshow("AI Navigation Guidance", frame)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    audio.speak("Application closed.", "en")
                    time.sleep(1)
                    break
            else:
                # Camera not open yet — wait for voice command
                time.sleep(0.1)

    finally:
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()
        audio.cleanup()
        print("[INFO] System shut down.")


if __name__ == "__main__":
    main()