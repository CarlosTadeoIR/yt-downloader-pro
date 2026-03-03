# core/checks.py

import shutil
import subprocess


def check_yt_dlp():
    try:
        result = subprocess.run(
            ["yt-dlp", "--version"],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except Exception:
        return False


def check_ffmpeg():
    return shutil.which("ffmpeg") is not None