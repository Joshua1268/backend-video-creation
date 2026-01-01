#!/bin/bash
# Script de test pour l'API avec configurations personnalisées

API_URL="http://localhost:8000"

echo "🧪 Tests de l'API Génération Vidéo"
echo "=================================="
echo ""

# Test 1 : Configuration basique
echo "📹 Test 1 : Configuration basique"
curl -X POST "$API_URL/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Les dauphins sont incroyables !"
  }' | jq '.'

echo -e "\n"

# Test 2 : Sous-titres personnalisés (gros, blancs, en bas)
echo "📹 Test 2 : Sous-titres blancs en bas"
curl -X POST "$API_URL/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Découvrez les merveilles de l océan.",
    "subtitle_config": {
      "font_size": 110,
      "color": "white",
      "stroke_color": "blue",
      "stroke_width": 5,
      "position": "bottom"
    }
  }' | jq '.'

echo -e "\n"

# Test 3 : Sous-titres avec fond semi-transparent
echo "📹 Test 3 : Sous-titres avec fond noir"
curl -X POST "$API_URL/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Les océans couvrent 70% de la planète.",
    "subtitle_config": {
      "font_size": 90,
      "color": "yellow",
      "stroke_color": "black",
      "stroke_width": 3,
      "position": "center",
      "bg_color": "rgba(0,0,0,0.8)",
      "bg_opacity": 0.8,
      "word_by_word": false
    }
  }' | jq '.'

echo -e "\n"

# Test 4 : Configuration complète
echo "📹 Test 4 : Configuration complète (7 images, couleurs custom)"
curl -X POST "$API_URL/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Les baleines bleues sont les plus grands animaux de la planète.",
    "voice": "fr-FR-DeniseNeural",
    "subtitle_config": {
      "font_size": 100,
      "color": "#FFD700",
      "stroke_color": "#000000",
      "stroke_width": 4,
      "position": "top",
      "word_by_word": true
    },
    "video_config": {
      "width": 1080,
      "height": 1920,
      "fps": 30,
      "num_images": 7,
      "apply_ken_burns": true,
      "background_music_volume": 0.2
    }
  }' | jq '.'

echo -e "\n"
echo "✅ Tests lancés ! Vérifiez les job_id retournés"
echo ""
echo "Pour vérifier le statut d'un job :"
echo "  curl $API_URL/status/JOB_ID"
echo ""
echo "Pour télécharger une vidéo :"
echo "  curl $API_URL/video/JOB_ID -o video.mp4"
