
from config import *

import PIL
import numpy
import moviepy
import edge_tts
import svgwrite
import shutil

print("=" * 45)
print("EDUCATIONAL VIDEO ENGINE")
print("=" * 45)

print("Channel:", CHANNEL_NAME)
print("Resolution:", WIDTH, "x", HEIGHT)
print("Frame rate:", FPS)
print("Narrator:", VOICE)

print("\nChecking libraries...")

print("[OK] Pillow")
print("[OK] NumPy")
print("[OK] MoviePy")
print("[OK] Edge-TTS")
print("[OK] SVGWrite")

ffmpeg = shutil.which("ffmpeg")
ffprobe = shutil.which("ffprobe")

if ffmpeg:
    print("[OK] FFmpeg")
else:
    print("[ERROR] FFmpeg not found")

if ffprobe:
    print("[OK] FFprobe")
else:
    print("[ERROR] FFprobe not found")

if ffmpeg and ffprobe:
    print("\nYour educational engine is ready!")
else:
    print("\nAdditional setup is required.")
