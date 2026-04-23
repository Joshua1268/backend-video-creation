#!/bin/bash
# Transfert rapide d'une vidéo spécifique vers Android
# Usage: ./quick_push.sh chemin/vers/video.mp4

if [ $# -eq 0 ]; then
    echo "❌ Usage: $0 <chemin_video.mp4>"
    echo ""
    echo "Exemples:"
    echo "  $0 output/final_video.mp4"
    echo "  $0 output/video_abc123.mp4"
    exit 1
fi

VIDEO_PATH="$1"
DEST="/sdcard/DCIM/ContentAuto/"

if [ ! -f "$VIDEO_PATH" ]; then
    echo "❌ Fichier introuvable: $VIDEO_PATH"
    exit 1
fi

VIDEO_NAME=$(basename "$VIDEO_PATH")

echo "📱 Transfert vers Android..."
echo "   Fichier: $VIDEO_NAME"

# Vérifier ADB
if ! command -v adb &> /dev/null; then
    echo "❌ ADB non trouvé"
    exit 1
fi

# Vérifier émulateur
DEVICE=$(adb devices | grep -w "device" | head -1 | awk '{print $1}')
if [ -z "$DEVICE" ]; then
    echo "❌ Aucun émulateur connecté"
    echo "💡 Démarrez un émulateur dans Android Studio"
    exit 1
fi

echo "   Appareil: $DEVICE"

# Créer le dossier
adb shell mkdir -p "$DEST" 2>/dev/null

# Transférer
echo "📤 Transfert en cours..."
if adb push "$VIDEO_PATH" "$DEST" > /dev/null 2>&1; then
    echo "✅ Vidéo transférée!"
    echo "📍 Emplacement: ${DEST}${VIDEO_NAME}"
    
    # Scanner le média
    adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE \
        -d "file://${DEST}${VIDEO_NAME}" > /dev/null 2>&1
    
    echo "📸 Média ajouté à la galerie"
else
    echo "❌ Échec du transfert"
    exit 1
fi
