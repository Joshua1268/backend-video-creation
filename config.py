#!/usr/bin/env python3
"""
Configuration centrale pour le générateur de vidéos virales
"""
from pathlib import Path
import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# API Keys
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")

# Dimensions vidéo (format TikTok/Shorts)
WIDTH = 1080
HEIGHT = 1920
FPS = 30

# Dossiers
OUTPUT_DIR = Path("output")
ASSETS_DIR = Path("assets")
AUDIO_DIR = ASSETS_DIR / "audio"
IMAGES_DIR = ASSETS_DIR / "images"
MUSIC_DIR = Path("music")
FONTS_DIR = Path("fonts")

# Audio (TTS)
VOICE = "en-US-ChristopherNeural"  # Voix par défaut
BACKGROUND_MUSIC_VOLUME = 0.1

# Paramètres TTS avancés (par défaut)
TTS_SPEED = 0.94  # Vitesse de la voix (0.5-2.0, default=1.0)
TTS_PITCH = "-10Hz"  # Hauteur de la voix (en Hz, ex: '-10Hz', '+25Hz')
TTS_STYLE = "neutral"  # Style de narration: neutral, narration, calm, cheerful, etc.
TTS_PAUSE_AFTER_SENTENCE = 400  # Pause en ms après les phrases (300-500ms recommandé)

# Sous-titres (défauts)
SUBTITLE_FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"  # Police bold TikTok-style
SUBTITLE_SIZE = 90
SUBTITLE_COLOR = "yellow"
SUBTITLE_STROKE_COLOR = "black"
SUBTITLE_STROKE_WIDTH = 3

# Transitions
TRANSITION_DURATION = 0.5

# Android Transfer
ANDROID_AUTO_TRANSFER = os.getenv("ANDROID_AUTO_TRANSFER", "false").lower() == "true"
ANDROID_EMULATOR_NAME = os.getenv("ANDROID_EMULATOR_NAME", "Pixel_7_API_34")
ANDROID_DESTINATION = os.getenv("ANDROID_DESTINATION", "/sdcard/DCIM/ContentAuto/")
ANDROID_AUTO_START_EMULATOR = os.getenv("ANDROID_AUTO_START_EMULATOR", "false").lower() == "true"

# ImageMagick (macOS)
if os.path.exists("/opt/homebrew/bin/magick"):
    os.environ["IMAGEMAGICK_BINARY"] = "/opt/homebrew/bin/magick"


def ensure_directories():
    """Crée les dossiers nécessaires."""
    for directory in [OUTPUT_DIR, AUDIO_DIR, IMAGES_DIR, MUSIC_DIR]:
        directory.mkdir(parents=True, exist_ok=True)
