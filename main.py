#!/usr/bin/env python3
"""
Générateur de Vidéos Virales pour TikTok/YouTube Shorts
Architecture modulaire - Point d'entrée principal
"""
import asyncio
from pathlib import Path

# Configuration
from config import (
    ensure_directories, WIDTH, HEIGHT, FPS,
    AUDIO_DIR, IMAGES_DIR, OUTPUT_DIR, INPUT_FILE,
    ANDROID_AUTO_TRANSFER, ANDROID_EMULATOR_NAME,
    ANDROID_DESTINATION, ANDROID_AUTO_START_EMULATOR
)

# Modules
from modules.audio import generate_audio, transcribe_audio
from modules.keywords import extract_keywords
from modules.themes import VISUAL_THEMES
from modules.music import get_free_background_music, get_music_from_url
from modules.android_transfer import transfer_to_android, diagnose_android_setup

# Import depuis l'ancien main pour video_creation
# TODO: Extraire create_video_with_config dans modules/video_creation.py
import sys
sys.path.insert(0, str(Path(__file__).parent))
from main_old import (
    create_video_with_config,
    download_images,
    download_videos
)


async def main():
    """Fonction principale d'orchestration."""
    print("=" * 60)
    print("🎬 GÉNÉRATEUR DE VIDÉOS VIRALES")
    print("=" * 60)
    
    ensure_directories()
    
    # Lire le texte
    if not Path(INPUT_FILE).exists():
        print(f"\n❌ Fichier '{INPUT_FILE}' introuvable!")
        print("Créez-le avec votre texte de narration.")
        return
    
    text = Path(INPUT_FILE).read_text(encoding='utf-8').strip()
    print(f"\n📝 Texte: {text[:100]}{'...' if len(text) > 100 else ''}")
    
    # Configuration
    visual_theme = 'stoicism'  # Thème par défaut
    use_videos = False
    num_images = 5
    
    print(f"\n🎨 Thème visuel: {visual_theme}")
    print(f"📹 Type média: {'Vidéos' if use_videos else 'Images'}")
    
    # 1. Génération audio
    print("\n📢 Génération audio...")
    audio_path = await generate_audio(text)
    
    # 2. Extraction keywords
    print("\n🔑 Extraction mots-clés...")
    keywords = extract_keywords(text, num_images, 'en')
    print(f"   Mots-clés: {keywords}")
    
    # 3. Téléchargement médias
    if use_videos:
        media_paths = download_videos(keywords, visual_theme)
    else:
        media_paths = download_images(keywords, visual_theme)
    
    # 4. Transcription
    print("\n🎤 Transcription audio...")
    transcription = transcribe_audio(audio_path)
    
    # 5. Musique de fond
    print("\n🎵 Récupération musique...")
    music_path = get_free_background_music()
    
    # 6. Création vidéo
    print("\n🎬 Montage vidéo...")
    output_path = OUTPUT_DIR / "final_video.mp4"
    
    video_path = create_video_with_config(
        media_paths,
        audio_path,
        transcription,
        subtitle_config=None,  # Utiliser défauts
        video_config=None,     # Utiliser défauts
        output_path=str(output_path)
    )
    
    print(f"\n✅ VIDÉO CRÉÉE: {video_path}")
    print(f"   Durée: ~{len(text.split()) * 0.5:.1f}s")
    print(f"   Format: {WIDTH}x{HEIGHT}")
    
    # 7. Transfert vers Android (si activé)
    if ANDROID_AUTO_TRANSFER:
        print("\n📱 Transfert vers Android...")
        success = transfer_to_android(
            video_path=str(output_path),
            destination=ANDROID_DESTINATION,
            auto_start_emulator=ANDROID_AUTO_START_EMULATOR,
            emulator_name=ANDROID_EMULATOR_NAME
        )
        
        if success:
            print(f"✅ Vidéo disponible sur l'émulateur!")
            print(f"   📍 Emplacement: {ANDROID_DESTINATION}")
        else:
            print("⚠️  Le transfert a échoué. Vérifiez la configuration Android.")
            print("   💡 Utilisez: python -m modules.android_transfer pour diagnostiquer")
    

if __name__ == "__main__":
    asyncio.run(main())
