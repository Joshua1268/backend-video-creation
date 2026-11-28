#!/usr/bin/env python3
"""
Test rapide du module Android Transfer
"""
from pathlib import Path
import sys

# Ajouter le dossier parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.android_transfer import (
    get_adb_path,
    list_available_emulators,
    list_android_devices,
    check_emulator_running
)

def test_android_setup():
    """Test de la configuration Android."""
    print("\n" + "=" * 60)
    print("🧪 TEST MODULE ANDROID TRANSFER")
    print("=" * 60)
    
    success = True
    
    # Test 1: ADB
    print("\n1️⃣  Test ADB...")
    adb = get_adb_path()
    if adb:
        print(f"   ✅ ADB trouvé: {adb}")
    else:
        print("   ❌ ADB non trouvé")
        success = False
    
    # Test 2: Émulateurs
    print("\n2️⃣  Test émulateurs disponibles...")
    emulators = list_available_emulators()
    if emulators:
        print(f"   ✅ {len(emulators)} émulateur(s) trouvé(s):")
        for emu in emulators:
            print(f"      - {emu}")
    else:
        print("   ⚠️  Aucun émulateur trouvé")
        print("      Créez un émulateur dans Android Studio")
    
    # Test 3: Appareils connectés
    print("\n3️⃣  Test appareils connectés...")
    devices = list_android_devices()
    if devices:
        print(f"   ✅ {len(devices)} appareil(s) connecté(s):")
        for device in devices:
            status_emoji = "✅" if device['status'] == 'device' else "⚠️"
            print(f"      {status_emoji} {device['id']} ({device['status']})")
    else:
        print("   ⚠️  Aucun appareil connecté")
        print("      Démarrez un émulateur pour tester le transfert")
    
    # Test 4: Émulateur en cours
    print("\n4️⃣  Test émulateur actif...")
    if check_emulator_running():
        print("   ✅ Au moins un émulateur est actif")
        print("   → Prêt pour le transfert automatique!")
    else:
        print("   ⚠️  Aucun émulateur actif")
        print("      Démarrez un émulateur pour activer le transfert")
    
    # Résumé
    print("\n" + "=" * 60)
    if success and check_emulator_running():
        print("✅ CONFIGURATION COMPLÈTE - Prêt à transférer!")
    elif success and emulators:
        print("⚠️  CONFIGURATION PARTIELLE")
        print("   → Démarrez un émulateur pour activer le transfert")
    else:
        print("❌ CONFIGURATION INCOMPLÈTE")
        print("   → Consultez docs/ANDROID_SETUP.md pour l'installation")
    print("=" * 60 + "\n")
    
    return success


if __name__ == "__main__":
    test_android_setup()
