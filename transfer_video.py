#!/usr/bin/env python3
"""
Script pour transférer une vidéo existante vers l'émulateur Android
"""
import sys
from pathlib import Path

# Ajouter le module au path
sys.path.insert(0, str(Path(__file__).parent))

from modules.android_transfer import transfer_to_android, diagnose_android_setup
from config import ANDROID_EMULATOR_NAME, ANDROID_DESTINATION


def main():
    """Transférer une vidéo existante."""
    
    # Chercher les vidéos disponibles
    output_dir = Path("output")
    videos = list(output_dir.glob("*.mp4"))
    
    if not videos:
        print("❌ Aucune vidéo trouvée dans output/")
        print("💡 Générez d'abord une vidéo avec: python3 main.py")
        return
    
    print("\n" + "=" * 60)
    print("📱 TRANSFERT VIDÉO VERS ANDROID")
    print("=" * 60)
    
    # Afficher les vidéos disponibles
    print(f"\n📹 Vidéos disponibles ({len(videos)}):")
    for i, video in enumerate(videos, 1):
        size_mb = video.stat().st_size / (1024 * 1024)
        print(f"  {i}. {video.name} ({size_mb:.1f} MB)")
    
    # Sélection
    if len(videos) == 1:
        choice = "1"
        print(f"\n➡️  Sélection automatique: {videos[0].name}")
    else:
        choice = input(f"\n🔢 Choisir une vidéo (1-{len(videos)}, ou 'a' pour toutes): ").strip()
    
    # Transférer
    if choice.lower() == 'a':
        # Transférer toutes les vidéos
        print(f"\n📤 Transfert de {len(videos)} vidéos...")
        
        success_count = 0
        for i, video in enumerate(videos, 1):
            print(f"\n[{i}/{len(videos)}] {video.name}")
            success = transfer_to_android(
                video_path=str(video),
                destination=ANDROID_DESTINATION,
                emulator_name=ANDROID_EMULATOR_NAME
            )
            if success:
                success_count += 1
        
        print(f"\n✅ {success_count}/{len(videos)} vidéos transférées!")
    
    else:
        # Transférer une seule vidéo
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(videos):
                video = videos[idx]
                
                print(f"\n📤 Transfert de {video.name}...")
                success = transfer_to_android(
                    video_path=str(video),
                    destination=ANDROID_DESTINATION,
                    emulator_name=ANDROID_EMULATOR_NAME
                )
                
                if success:
                    print("\n✅ Transfert terminé!")
                    print(f"📍 Emplacement: {ANDROID_DESTINATION}{video.name}")
                    print("\n💡 Ouvrez la galerie sur l'émulateur pour voir la vidéo")
                else:
                    print("\n❌ Le transfert a échoué")
                    print("💡 Vérifiez avec: python3 -m modules.android_transfer")
            else:
                print("❌ Choix invalide")
        
        except ValueError:
            print("❌ Entrée invalide")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interruption utilisateur")
        sys.exit(0)
