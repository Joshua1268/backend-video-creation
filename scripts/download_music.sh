#!/bin/bash
# Script pour télécharger des musiques libres de droits

MUSIC_DIR="music"
mkdir -p "$MUSIC_DIR"

echo "🎵 Téléchargement de musiques libres de droits"
echo "=============================================="
echo ""

# Fonction pour télécharger une musique
download_music() {
    local name=$1
    local url=$2
    local output="$MUSIC_DIR/$name.mp3"
    
    echo "📥 Téléchargement: $name..."
    if curl -L -o "$output" "$url" 2>/dev/null; then
        echo "   ✓ $name téléchargée"
    else
        echo "   ✗ Échec pour $name"
    fi
}

# Menu interactif
echo "Choisissez les musiques à télécharger:"
echo ""
echo "1. Toutes les musiques Bensound (recommandé)"
echo "2. Musiques joyeuses/énergiques"
echo "3. Musiques calmes/relaxantes"
echo "4. Musiques modernes/dynamiques"
echo "5. Une musique spécifique"
echo "6. Quitter"
echo ""
read -p "Votre choix (1-6): " choice

case $choice in
    1)
        echo ""
        echo "📦 Téléchargement de toutes les musiques Bensound..."
        echo ""
        download_music "ukulele" "https://www.bensound.com/bensound-music/bensound-ukulele.mp3"
        download_music "sunny" "https://www.bensound.com/bensound-music/bensound-sunny.mp3"
        download_music "creative-minds" "https://www.bensound.com/bensound-music/bensound-creativeminds.mp3"
        download_music "acoustic-breeze" "https://www.bensound.com/bensound-music/bensound-acousticbreeze.mp3"
        download_music "summer" "https://www.bensound.com/bensound-music/bensound-summer.mp3"
        download_music "happy-rock" "https://www.bensound.com/bensound-music/bensound-happyrock.mp3"
        download_music "inspiring" "https://www.bensound.com/bensound-music/bensound-inspire.mp3"
        ;;
    2)
        echo ""
        echo "🎉 Téléchargement musiques joyeuses..."
        echo ""
        download_music "ukulele" "https://www.bensound.com/bensound-music/bensound-ukulele.mp3"
        download_music "sunny" "https://www.bensound.com/bensound-music/bensound-sunny.mp3"
        download_music "summer" "https://www.bensound.com/bensound-music/bensound-summer.mp3"
        download_music "happy-rock" "https://www.bensound.com/bensound-music/bensound-happyrock.mp3"
        ;;
    3)
        echo ""
        echo "😌 Téléchargement musiques calmes..."
        echo ""
        download_music "acoustic-breeze" "https://www.bensound.com/bensound-music/bensound-acousticbreeze.mp3"
        download_music "relaxing" "https://www.bensound.com/bensound-music/bensound-relaxing.mp3"
        download_music "slow-motion" "https://www.bensound.com/bensound-music/bensound-slowmotion.mp3"
        ;;
    4)
        echo ""
        echo "🚀 Téléchargement musiques modernes..."
        echo ""
        download_music "creative-minds" "https://www.bensound.com/bensound-music/bensound-creativeminds.mp3"
        download_music "dubstep" "https://www.bensound.com/bensound-music/bensound-dubstep.mp3"
        download_music "energy" "https://www.bensound.com/bensound-music/bensound-energy.mp3"
        ;;
    5)
        echo ""
        echo "Musiques disponibles:"
        echo "  1. Ukulele (joyeux)"
        echo "  2. Sunny (énergique)"
        echo "  3. Creative Minds (moderne)"
        echo "  4. Acoustic Breeze (calme)"
        echo "  5. Summer (estival)"
        echo "  6. Happy Rock (rock joyeux)"
        echo "  7. Inspiring (motivant)"
        echo "  8. Relaxing (relaxant)"
        echo "  9. Dubstep (électronique)"
        echo "  10. Energy (dynamique)"
        echo ""
        read -p "Numéro de la musique: " music_choice
        
        case $music_choice in
            1) download_music "ukulele" "https://www.bensound.com/bensound-music/bensound-ukulele.mp3" ;;
            2) download_music "sunny" "https://www.bensound.com/bensound-music/bensound-sunny.mp3" ;;
            3) download_music "creative-minds" "https://www.bensound.com/bensound-music/bensound-creativeminds.mp3" ;;
            4) download_music "acoustic-breeze" "https://www.bensound.com/bensound-music/bensound-acousticbreeze.mp3" ;;
            5) download_music "summer" "https://www.bensound.com/bensound-music/bensound-summer.mp3" ;;
            6) download_music "happy-rock" "https://www.bensound.com/bensound-music/bensound-happyrock.mp3" ;;
            7) download_music "inspiring" "https://www.bensound.com/bensound-music/bensound-inspire.mp3" ;;
            8) download_music "relaxing" "https://www.bensound.com/bensound-music/bensound-relaxing.mp3" ;;
            9) download_music "dubstep" "https://www.bensound.com/bensound-music/bensound-dubstep.mp3" ;;
            10) download_music "energy" "https://www.bensound.com/bensound-music/bensound-energy.mp3" ;;
            *) echo "❌ Choix invalide" ;;
        esac
        ;;
    6)
        echo "👋 Au revoir!"
        exit 0
        ;;
    *)
        echo "❌ Choix invalide"
        exit 1
        ;;
esac

echo ""
echo "✅ Téléchargement terminé!"
echo ""
echo "📁 Musiques disponibles dans: $MUSIC_DIR/"
ls -lh "$MUSIC_DIR"/*.mp3 2>/dev/null || echo "Aucune musique téléchargée"
echo ""
echo "💡 Conseil: Renommez une musique en 'background.mp3' pour l'utiliser par défaut"
echo "   Exemple: cp $MUSIC_DIR/sunny.mp3 $MUSIC_DIR/background.mp3"
echo ""
echo "🎵 Attribution requise pour Bensound:"
echo "   Music from https://www.bensound.com"
