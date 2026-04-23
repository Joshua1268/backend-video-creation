#!/usr/bin/env python3
"""
Script d'assistance pour configurer le transfert Android
"""
import sys
from pathlib import Path

# Ajouter le dossier parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.android_transfer import (
    diagnose_android_setup,
    list_available_emulators,
    list_android_devices,
    transfer_to_android,
    start_emulator
)


def main():
    """Menu interactif pour gérer Android."""
    print("\n" + "=" * 60)
    print("🤖 ASSISTANT CONFIGURATION ANDROID")
    print("=" * 60)
    
    while True:
        print("\nOptions:")
        print("  1. Diagnostic complet")
        print("  2. Lister les émulateurs disponibles")
        print("  3. Lister les appareils connectés")
        print("  4. Démarrer un émulateur")
        print("  5. Tester le transfert d'une vidéo")
        print("  6. Configurer le fichier .env")
        print("  0. Quitter")
        
        choice = input("\nVotre choix: ").strip()
        
        if choice == "1":
            diagnose_android_setup()
        
        elif choice == "2":
            emulators = list_available_emulators()
            if emulators:
                print(f"\n📱 Émulateurs disponibles ({len(emulators)}):")
                for i, emu in enumerate(emulators, 1):
                    print(f"  {i}. {emu}")
            else:
                print("\n⚠️  Aucun émulateur trouvé")
                print("   Créez un émulateur dans Android Studio")
        
        elif choice == "3":
            devices = list_android_devices()
            if devices:
                print(f"\n🔌 Appareils connectés ({len(devices)}):")
                for device in devices:
                    status_emoji = "✅" if device['status'] == 'device' else "⚠️"
                    print(f"  {status_emoji} {device['id']} ({device['status']})")
            else:
                print("\n⚠️  Aucun appareil connecté")
        
        elif choice == "4":
            emulators = list_available_emulators()
            if not emulators:
                print("\n⚠️  Aucun émulateur disponible")
                continue
            
            print("\nÉmulateurs disponibles:")
            for i, emu in enumerate(emulators, 1):
                print(f"  {i}. {emu}")
            
            emu_choice = input("\nNuméro de l'émulateur à démarrer (ou nom complet): ").strip()
            
            try:
                if emu_choice.isdigit():
                    idx = int(emu_choice) - 1
                    if 0 <= idx < len(emulators):
                        emulator_name = emulators[idx]
                    else:
                        print("❌ Numéro invalide")
                        continue
                else:
                    emulator_name = emu_choice
                
                start_emulator(emulator_name)
            
            except Exception as e:
                print(f"❌ Erreur: {e}")
        
        elif choice == "5":
            # Tester le transfert
            print("\n📤 Test de transfert")
            
            # Chercher une vidéo dans output/
            output_dir = Path(__file__).parent.parent / "output"
            videos = list(output_dir.glob("*.mp4"))
            
            if not videos:
                print("⚠️  Aucune vidéo trouvée dans output/")
                print("   Générez d'abord une vidéo avec: python main.py")
                continue
            
            print("\nVidéos disponibles:")
            for i, video in enumerate(videos, 1):
                size_mb = video.stat().st_size / (1024 * 1024)
                print(f"  {i}. {video.name} ({size_mb:.1f} MB)")
            
            video_choice = input("\nNuméro de la vidéo à transférer: ").strip()
            
            try:
                idx = int(video_choice) - 1
                if 0 <= idx < len(videos):
                    video_path = videos[idx]
                    
                    destination = input("\nDestination sur Android [/sdcard/DCIM/]: ").strip()
                    if not destination:
                        destination = "/sdcard/DCIM/"
                    
                    success = transfer_to_android(
                        str(video_path),
                        destination=destination,
                        auto_start_emulator=False
                    )
                    
                    if success:
                        print("\n✅ Transfert réussi!")
                    else:
                        print("\n❌ Le transfert a échoué")
                else:
                    print("❌ Numéro invalide")
            
            except ValueError:
                print("❌ Entrée invalide")
            except Exception as e:
                print(f"❌ Erreur: {e}")
        
        elif choice == "6":
            # Configurer .env
            print("\n⚙️  CONFIGURATION .env")
            
            env_file = Path(__file__).parent.parent / ".env"
            env_example = Path(__file__).parent.parent / ".env.example"
            
            if not env_file.exists() and env_example.exists():
                import shutil
                shutil.copy(env_example, env_file)
                print(f"✅ Fichier .env créé depuis .env.example")
            
            print("\nConfiguration actuelle recommandée:")
            print("  ANDROID_AUTO_TRANSFER=true")
            
            emulators = list_available_emulators()
            if emulators:
                print(f"  ANDROID_EMULATOR_NAME={emulators[0]}")
            else:
                print("  ANDROID_EMULATOR_NAME=Pixel_7_API_34")
            
            print("  ANDROID_DESTINATION=/sdcard/DCIM/ContentAuto/")
            print("  ANDROID_AUTO_START_EMULATOR=false")
            
            print(f"\n📝 Éditez le fichier: {env_file}")
        
        elif choice == "0":
            print("\n👋 Au revoir!")
            break
        
        else:
            print("❌ Choix invalide")


if __name__ == "__main__":
    main()
