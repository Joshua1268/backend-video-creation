# 🎬 Générateur de Vidéos Virales 9:16

Script Python automatisé pour créer des vidéos au format vertical (1080x1920) optimisées pour YouTube Shorts et TikTok.

## 📋 Fonctionnalités

- ✅ Génération audio avec voix française (edge-tts)
- ✅ Téléchargement automatique d'images HD depuis Pollinations.ai
- ✅ Effet Ken Burns (zoom dynamique) sur les images
- ✅ Sous-titres mot par mot avec Whisper AI
- ✅ Musique de fond avec volume ajustable
- ✅ Transitions fluides (crossfade)
- ✅ Export optimisé pour les réseaux sociaux

## 🚀 Installation

### 1. Installer FFmpeg (requis)
```bash
brew install ffmpeg
```

### 2. Installer ImageMagick (pour les sous-titres)
```bash
brew install imagemagick
```

### 3. Installer les dépendances Python
```bash
pip install -r requirements.txt
```

## 📁 Structure du projet

```
content_automatisation/
├── main.py              # Script principal
├── input.txt            # Texte source pour la vidéo
├── requirements.txt     # Dépendances Python
├── assets/
│   ├── audio/          # Audio généré (voice.mp3)
│   └── images/         # Images téléchargées
├── music/              # Musique de fond (background.mp3)
├── fonts/              # Polices personnalisées
└── output/             # Vidéo finale (final_video.mp4)
```

## 🎯 Utilisation

### 1. Modifier le texte source
Éditez le fichier `input.txt` avec votre contenu :
```
Saviez-vous que les dauphins dorment avec un seul œil fermé ?
Ces créatures fascinantes...
```

### 2. (Optionnel) Ajouter une musique de fond
Placez votre fichier MP3 dans le dossier `music/` et nommez-le `background.mp3`

### 3. Lancer le script
```bash
python main.py
```

### 4. Récupérer la vidéo
La vidéo finale sera disponible dans `output/final_video.mp4`

## ⚙️ Configuration

Vous pouvez personnaliser les paramètres dans `main.py` :

```python
# Format vidéo
WIDTH = 1080
HEIGHT = 1920
FPS = 30

# Audio
VOICE = "fr-FR-RemyNeural"  # Voix française
BACKGROUND_MUSIC_VOLUME = 0.1  # 10% du volume

# Transitions
TRANSITION_DURATION = 0.5  # 0.5 secondes

# Sous-titres
SUBTITLE_FONT = "Montserrat-Bold"
SUBTITLE_SIZE = 90
SUBTITLE_COLOR = "yellow"
SUBTITLE_STROKE_COLOR = "black"
SUBTITLE_STROKE_WIDTH = 3
```

## 🎨 Personnalisation des sous-titres

Le script utilise par défaut la police **Montserrat Bold**. Si elle n'est pas installée, utilisez :
- `Arial-Bold`
- `Helvetica-Bold`
- Ou installez Montserrat : [Google Fonts](https://fonts.google.com/specimen/Montserrat)

## 🔧 Dépendances principales

- **edge-tts** : Génération de voix française naturelle
- **moviepy** : Montage vidéo
- **openai-whisper** : Transcription et sous-titres
- **pillow** : Traitement d'images
- **requests** : Téléchargement d'images

## 📝 Processus automatisé

1. 📖 Lecture du texte depuis `input.txt`
2. 🎙️ Génération de l'audio avec voix française
3. 🔍 Extraction automatique de 5 mots-clés
4. 🖼️ Téléchargement de 5 images HD (1080x1920)
5. 🎬 Application d'effets Ken Burns sur chaque image
6. 📝 Transcription audio et génération des sous-titres
7. 🎵 Ajout de la musique de fond (si disponible)
8. 💾 Export de la vidéo finale

## ⏱️ Temps de traitement

- Texte court (30-60s) : ~5-10 minutes
- Texte moyen (60-120s) : ~10-20 minutes

(Dépend de la puissance de votre Mac et de la connexion internet)

## 🐛 Résolution de problèmes

### Erreur ImageMagick
Si vous obtenez une erreur liée à ImageMagick, vérifiez le chemin :
```bash
which magick
```
Mettez à jour le chemin dans `main.py` si nécessaire.

### Erreur FFmpeg
Vérifiez l'installation :
```bash
ffmpeg -version
```

### Police introuvable
Changez `SUBTITLE_FONT` dans le script pour une police installée sur votre système.

## 📱 Format de sortie

- **Résolution** : 1080x1920 (9:16)
- **Codec vidéo** : H.264
- **Codec audio** : AAC
- **FPS** : 30
- **Optimisé pour** : YouTube Shorts, TikTok, Instagram Reels

## 🎓 Exemples de textes viraux

Le script fonctionne particulièrement bien avec :
- 💡 Faits intéressants et surprenants
- 🧠 Astuces et conseils pratiques
- 📚 Anecdotes historiques
- 🔬 Curiosités scientifiques
- 🌍 Informations de culture générale

## 📄 Licence

Ce projet est libre d'utilisation pour vos créations de contenu.

## 🙏 Crédits

- Voix : Microsoft Edge TTS
- Images : Pollinations.ai (Flux model)
- Transcription : OpenAI Whisper

---

**Bonne création de contenu viral ! 🚀✨**
