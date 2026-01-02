#!/bin/bash

# Script de téléchargement de musiques libres de droits
# Pour la niche "The Silent Authority" (SilasNotes)
# Styles: Dark Ambient, Cinematic, Phonk Slowed, Classical Dark

set -e

MUSIC_DIR="music"
mkdir -p "$MUSIC_DIR"

echo "🎵 Téléchargement de musiques Dark/Cinematic pour SilasNotes"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Fonction de téléchargement
download_music() {
    local name=$1
    local url=$2
    local filename=$3
    local style=$4
    
    if [ -f "$MUSIC_DIR/$filename" ]; then
        echo "✓ $name [$style] - déjà téléchargé"
    else
        echo "⬇️  Téléchargement: $name [$style]..."
        curl -L -o "$MUSIC_DIR/$filename" "$url" 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "   ✅ $name téléchargé avec succès"
        else
            echo "   ❌ Échec du téléchargement de $name"
        fi
    fi
}

echo ""
echo "📁 Dossier de destination: $MUSIC_DIR"
echo ""

# Dark Ambient / Cinematic (Incompetech - CC BY 4.0)
echo "🌑 DARK AMBIENT / CINEMATIC"
echo "─────────────────────────────"
download_music "Dark Fog" \
    "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Dark%20Fog.mp3" \
    "dark_fog_ambient.mp3" \
    "Dark Ambient"

download_music "Tabula Rasa" \
    "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Tabula%20Rasa.mp3" \
    "tabula_rasa_dark.mp3" \
    "Dark Cinematic"

download_music "Oppressive Gloom" \
    "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Oppressive%20Gloom.mp3" \
    "oppressive_gloom.mp3" \
    "Dark Atmospheric"

echo ""
echo "⚡ TENSION / SUSPENSE"
echo "─────────────────────────────"
download_music "Killers" \
    "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Killers.mp3" \
    "killers_suspense.mp3" \
    "Suspense"

download_music "Teller of the Tales" \
    "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Teller%20of%20the%20Tales.mp3" \
    "teller_mysterious.mp3" \
    "Mysterious"

echo ""
echo "🎹 DEEP / MINIMALIST"
echo "─────────────────────────────"
download_music "Desert City" \
    "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Desert%20City.mp3" \
    "desert_city_minimal.mp3" \
    "Minimalist"

download_music "Hypnothis" \
    "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Hypnothis.mp3" \
    "hypnothis_deep.mp3" \
    "Deep Bass"

echo ""
echo "🎭 DRAMATIC"
echo "─────────────────────────────"
download_music "Long Note Four" \
    "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Long%20Note%20Four.mp3" \
    "long_note_dramatic.mp3" \
    "Dramatic"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Téléchargement terminé !"
echo ""
echo "📊 Statistiques:"
ls -lh "$MUSIC_DIR" | grep ".mp3" | wc -l | xargs echo "   Musiques téléchargées:"
du -sh "$MUSIC_DIR" | awk '{print "   Espace utilisé: " $1}'
echo ""
echo "💡 Ces musiques sont optimisées pour la niche 'The Silent Authority'"
echo "   Styles: Dark Ambient, Cinematic, Suspense, Minimalist, Dramatic"
echo "   Source: Incompetech.com (Kevin MacLeod - CC BY 4.0)"
echo ""
echo "🎬 Utilisation avec l'API:"
echo "   {\"video_config\": {\"use_default_music\": true}}"
echo ""
echo "📝 Attribution requise pour usage commercial:"
echo "   'Music by Kevin MacLeod (incompetech.com)'"
echo ""
