#!/usr/bin/env python3
"""
Module de transfert automatique vers émulateur Android
Utilise ADB pour transférer les vidéos créées vers l'émulateur
"""
import subprocess
import shutil
from pathlib import Path
from typing import Optional, List


def check_adb_available() -> bool:
    """Vérifie si ADB est disponible dans le système."""
    return shutil.which("adb") is not None


def get_adb_path() -> Optional[str]:
    """
    Trouve le chemin vers ADB.
    Recherche dans les emplacements standards d'Android Studio sur macOS.
    """
    # Vérifier si adb est dans le PATH
    adb_path = shutil.which("adb")
    if adb_path:
        return adb_path
    
    # Chemins standards pour Android Studio sur macOS
    possible_paths = [
        Path.home() / "Library/Android/sdk/platform-tools/adb",
        "/Users/Shared/AndroidSDK/platform-tools/adb",
        Path.home() / "Android/Sdk/platform-tools/adb",
    ]
    
    for path in possible_paths:
        if path.exists():
            return str(path)
    
    return None


def list_android_devices() -> List[dict]:
    """
    Liste tous les appareils/émulateurs Android connectés.
    
    Returns:
        Liste de dictionnaires avec device_id et status
    """
    adb_path = get_adb_path()
    if not adb_path:
        print("❌ ADB non trouvé. Assurez-vous qu'Android Studio est installé.")
        return []
    
    try:
        result = subprocess.run(
            [adb_path, "devices"],
            capture_output=True,
            text=True,
            check=True
        )
        
        devices = []
        lines = result.stdout.strip().split('\n')[1:]  # Skip "List of devices attached"
        
        for line in lines:
            if line.strip():
                parts = line.split('\t')
                if len(parts) >= 2:
                    devices.append({
                        'id': parts[0],
                        'status': parts[1]
                    })
        
        return devices
    
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de la liste des appareils: {e}")
        return []
    except FileNotFoundError:
        print("❌ ADB non trouvé dans le PATH")
        return []


def check_emulator_running() -> bool:
    """Vérifie si au moins un émulateur est en cours d'exécution."""
    devices = list_android_devices()
    return len(devices) > 0 and any(d['status'] == 'device' for d in devices)


def start_emulator(emulator_name: str = "Pixel_7_API_34") -> bool:
    """
    Démarre l'émulateur Android.
    
    Args:
        emulator_name: Nom de l'émulateur (par défaut Pixel_7_API_34)
    
    Returns:
        True si le démarrage a réussi, False sinon
    """
    # Trouver le chemin vers l'émulateur
    emulator_paths = [
        Path.home() / "Library/Android/sdk/emulator/emulator",
        "/Users/Shared/AndroidSDK/emulator/emulator",
        Path.home() / "Android/Sdk/emulator/emulator",
    ]
    
    emulator_path = None
    for path in emulator_paths:
        if path.exists():
            emulator_path = str(path)
            break
    
    if not emulator_path:
        emulator_path = shutil.which("emulator")
    
    if not emulator_path:
        print("❌ Émulateur non trouvé. Vérifiez votre installation Android Studio.")
        return False
    
    try:
        print(f"🚀 Démarrage de l'émulateur {emulator_name}...")
        # Lancer en arrière-plan
        subprocess.Popen(
            [emulator_path, "-avd", emulator_name, "-no-snapshot-load"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        print("⏳ Émulateur en cours de démarrage (peut prendre 1-2 minutes)...")
        return True
    
    except Exception as e:
        print(f"❌ Erreur lors du démarrage de l'émulateur: {e}")
        return False


def transfer_to_android(
    video_path: str,
    destination: str = "/sdcard/DCIM/",
    device_id: Optional[str] = None,
    auto_start_emulator: bool = False,
    emulator_name: str = "Pixel_7_API_34"
) -> bool:
    """
    Transfère une vidéo vers un appareil/émulateur Android.
    
    Args:
        video_path: Chemin vers la vidéo à transférer
        destination: Dossier de destination sur Android (défaut: /sdcard/DCIM/)
        device_id: ID de l'appareil spécifique (None = premier disponible)
        auto_start_emulator: Démarrer automatiquement l'émulateur si aucun n'est détecté
        emulator_name: Nom de l'émulateur à démarrer
    
    Returns:
        True si le transfert a réussi, False sinon
    """
    # Vérifier que le fichier existe
    video_file = Path(video_path)
    if not video_file.exists():
        print(f"❌ Fichier vidéo introuvable: {video_path}")
        return False
    
    # Trouver ADB
    adb_path = get_adb_path()
    if not adb_path:
        print("❌ ADB non trouvé.")
        print("💡 Ajoutez ADB au PATH ou installez Android Studio SDK Platform Tools")
        return False
    
    # Vérifier les appareils connectés
    devices = list_android_devices()
    
    if not devices or not any(d['status'] == 'device' for d in devices):
        print("⚠️  Aucun émulateur/appareil connecté détecté.")
        
        if auto_start_emulator:
            print("🔄 Tentative de démarrage de l'émulateur...")
            if start_emulator(emulator_name):
                import time
                print("⏳ Attente du démarrage de l'émulateur (30 secondes)...")
                time.sleep(30)
                devices = list_android_devices()
                
                if not devices:
                    print("❌ L'émulateur n'a pas démarré correctement.")
                    return False
            else:
                return False
        else:
            print("\n💡 Pour démarrer automatiquement l'émulateur, utilisez:")
            print("   auto_start_emulator=True")
            return False
    
    # Sélectionner l'appareil
    target_device = None
    if device_id:
        target_device = next((d for d in devices if d['id'] == device_id), None)
        if not target_device:
            print(f"❌ Appareil {device_id} non trouvé")
            return False
    else:
        # Prendre le premier appareil disponible
        target_device = next((d for d in devices if d['status'] == 'device'), None)
    
    if not target_device:
        print("❌ Aucun appareil disponible pour le transfert")
        return False
    
    print(f"\n📱 Appareil cible: {target_device['id']}")
    
    # Créer le dossier de destination si nécessaire
    try:
        cmd = [adb_path]
        if device_id:
            cmd.extend(["-s", device_id])
        cmd.extend(["shell", "mkdir", "-p", destination])
        
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError:
        pass  # Le dossier existe peut-être déjà
    
    # Transférer le fichier
    try:
        print(f"📤 Transfert de {video_file.name}...")
        
        cmd = [adb_path]
        if device_id:
            cmd.extend(["-s", device_id])
        cmd.extend(["push", str(video_file), destination])
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        
        print("✅ Vidéo transférée avec succès!")
        print(f"📍 Emplacement: {destination}{video_file.name}")
        
        # Scanner le média pour qu'il apparaisse dans la galerie
        scan_cmd = [adb_path]
        if device_id:
            scan_cmd.extend(["-s", device_id])
        scan_cmd.extend([
            "shell",
            "am", "broadcast",
            "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
            "-d", f"file://{destination}{video_file.name}"
        ])
        
        subprocess.run(scan_cmd, capture_output=True)
        print("📸 Média ajouté à la galerie")
        
        return True
    
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors du transfert: {e}")
        if e.stderr:
            print(f"   Détails: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
        return False


def list_available_emulators() -> List[str]:
    """
    Liste tous les émulateurs Android disponibles.
    
    Returns:
        Liste des noms d'émulateurs
    """
    emulator_paths = [
        Path.home() / "Library/Android/sdk/emulator/emulator",
        "/Users/Shared/AndroidSDK/emulator/emulator",
        Path.home() / "Android/Sdk/emulator/emulator",
    ]
    
    emulator_path = None
    for path in emulator_paths:
        if path.exists():
            emulator_path = str(path)
            break
    
    if not emulator_path:
        emulator_path = shutil.which("emulator")
    
    if not emulator_path:
        return []
    
    try:
        result = subprocess.run(
            [emulator_path, "-list-avds"],
            capture_output=True,
            text=True,
            check=True
        )
        
        emulators = [line.strip() for line in result.stdout.strip().split('\n') if line.strip()]
        return emulators
    
    except Exception:
        return []


# Fonction de diagnostic pour l'utilisateur
def diagnose_android_setup():
    """Affiche un diagnostic de la configuration Android."""
    print("\n" + "=" * 60)
    print("🔍 DIAGNOSTIC CONFIGURATION ANDROID")
    print("=" * 60)
    
    # Vérifier ADB
    adb_path = get_adb_path()
    if adb_path:
        print(f"✅ ADB trouvé: {adb_path}")
    else:
        print("❌ ADB non trouvé")
        print("   Installez Android Studio SDK Platform Tools")
    
    # Lister les émulateurs disponibles
    emulators = list_available_emulators()
    if emulators:
        print(f"\n📱 Émulateurs disponibles ({len(emulators)}):")
        for emu in emulators:
            print(f"   - {emu}")
    else:
        print("\n⚠️  Aucun émulateur trouvé")
        print("   Créez un émulateur dans Android Studio")
    
    # Lister les appareils connectés
    devices = list_android_devices()
    if devices:
        print(f"\n🔌 Appareils connectés ({len(devices)}):")
        for device in devices:
            status_emoji = "✅" if device['status'] == 'device' else "⚠️"
            print(f"   {status_emoji} {device['id']} ({device['status']})")
    else:
        print("\n⚠️  Aucun appareil connecté")
        print("   Démarrez un émulateur ou connectez un appareil")
    
    print("=" * 60 + "\n")


if __name__ == "__main__":
    # Test du module
    diagnose_android_setup()
