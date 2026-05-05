# ============================================================
#  audio.py  –  Interruptible Text-to-Speech via Subprocess
# ============================================================
"""
Launches speech as a subprocess (speak_once.py) so that:
  - New speech IMMEDIATELY terminates the old one (no waiting).
  - The main detection loop is never blocked.
"""

import subprocess
import sys
import os


# Path to speak_once.py (same directory as this file)
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_SPEAK_SCRIPT = os.path.join(_SCRIPT_DIR, "speak_once.py")


class AudioGuidance:
    """Manages interruptible text-to-speech via subprocess."""

    def __init__(self):
        self._current_proc = None

    def speak(self, text: str, lang_code: str = "en") -> None:
        """
        Speak *text*, immediately terminating any speech that is
        still in progress. Passes the language code to the subprocess.
        """
        print(f"  SPEAKING ({lang_code}): {text}")

        # Kill previous speech if it is still running
        if self._current_proc is not None and self._current_proc.poll() is None:
            try:
                self._current_proc.terminate()
            except Exception:
                pass

        # Launch new speech in a subprocess with language code
        # Use sys.executable so the SAME Python (venv-aware) is used
        self._current_proc = subprocess.Popen(
            [sys.executable, _SPEAK_SCRIPT, text, lang_code],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )

    def cleanup(self) -> None:
        """Terminate any running speech process."""
        if self._current_proc is not None and self._current_proc.poll() is None:
            try:
                self._current_proc.terminate()
            except Exception:
                pass
