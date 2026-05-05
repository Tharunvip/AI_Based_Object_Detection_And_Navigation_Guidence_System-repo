# ============================================================
#  guidance.py  –  Navigation Guidance Logic
# ============================================================
"""
Analyses detected-object positions and produces human-readable
navigation instructions for the visually impaired user.

Features:
  - Multi-language support (English, Telugu, Hindi, Tamil, Kannada, Malayalam)
  - Region classification (Left / Centre / Right)
  - Focal-length distance estimation
  - Change detection (only speak when situation changes)
"""

import time

from config import (
    LEFT_BOUNDARY,
    RIGHT_BOUNDARY,
    CLASS_SIZES,
    FOCAL_LENGTH,
    MAX_DISTANCE,
    MIN_MOVE_CHANGE,
    SPEAK_INTERVAL,
    DANGER_WEIGHTS
)
from languages import TRANSLATIONS


# ── Module-level state for change detection ─────────────────
_last_guidance_time = 0.0
_last_message = None
_last_closest = None       # (label, side, distance)


def classify_region(center_x_ratio: float) -> str:
    """
    Classify the horizontal position into a named region.

    Returns "left", "front", or "right".
    """
    if center_x_ratio < LEFT_BOUNDARY:
        return "left"
    elif center_x_ratio > RIGHT_BOUNDARY:
        return "right"
    else:
        return "front"


def calculate_danger_score(obstacle: dict) -> float:
    """
    Calculate mathematical danger score. LOWER IS MORE DANGEROUS.
    Formula: (Distance * 10) + Object Weight.
    """
    dist = obstacle["distance"]
    label = obstacle["label"]
    weight = DANGER_WEIGHTS.get(label, DANGER_WEIGHTS["default"])
    return (dist * 10.0) + weight


def calculate_distance(label: str, bbox_width: float) -> float | None:
    """
    Estimate distance in metres using the pinhole camera model:
        distance = (real_width × focal_length) / bbox_width

    Returns None if the object class has no known width.
    """
    real_width = CLASS_SIZES.get(label)
    if real_width is None or bbox_width <= 0:
        return None
    dist = (real_width * FOCAL_LENGTH) / float(bbox_width)
    dist = round(max(0.3, min(MAX_DISTANCE, dist)), 1)
    return float(dist)


def generate_instruction(obstacles: list[dict], current_language: str = "english") -> str | None:
    """
    Given a list of obstacle dicts, return the most important
    guidance message using the Priority Danger Algorithm.
    """
    global _last_guidance_time, _last_message, _last_closest

    now = time.time()
    if now - _last_guidance_time < SPEAK_INTERVAL:
        return None

    # Load translation dictionary for the selected language
    # Fallback to English if an unknown language is set
    lang_dict = TRANSLATIONS.get(current_language.lower(), TRANSLATIONS["english"])

    # ── No obstacles → clear path ──────────────────────────
    if not obstacles:
        msg = lang_dict["object"]["clear"]
        _last_guidance_time = now
        if msg == _last_message:
            return None
        _last_message = msg
        _last_closest = None
        return msg

    # ── Sort by DANGER SCORE (Priority Algorithm) ──────────
    scored_obstacles = [(obs, calculate_danger_score(obs)) for obs in obstacles]
    scored_obstacles.sort(key=lambda x: x[1])
    closest = scored_obstacles[0][0]
    
    side = closest["position"]
    dist = closest["distance"]
    label = closest["label"]

    # ── Change detection ───────────────────────────────────
    changed = False
    if _last_closest is None:
        changed = True
    else:
        prev_label, prev_side, prev_dist = _last_closest
        if prev_side != side or prev_label != label:
            changed = True
        elif abs(prev_dist - dist) >= MIN_MOVE_CHANGE:
            changed = True

    if not changed:
        return None

    # ── Fetch translation string ───────────────────────────
    category = "person" if label == "person" else "object"
    msg = lang_dict[category][side]

    _last_guidance_time = now
    _last_message = msg
    _last_closest = (label, side, dist)
    return msg
