# Générateur de Vidéos Virales TikTok/YouTube Shorts

Système automatisé de création de vidéos 9:16 avec narration IA, sous-titres animés, et visuels thématiques. Architecture modulaire professionnelle.

## Fonctionnalités

- **Narration IA** : edge-tts avec 20+ voix (FR, EN, ES...)
- **7 Thèmes visuels** : Stoïcisme, Nature, Luxe, Business, etc.
- **Images OU Vidéos courtes** : Adaptation selon viral intent
- **Sous-titres animés** : Mot-par-mot avec personnalisation complète
- **Boucles parfaites** : Transition seamless fin→début
- **Musique de fond** : 8 tracks libres + upload custom
- **API REST** : Intégration n8n/Zapier/Make
- **Architecture modulaire** : Code propre et scalable

---

## Installation

### Prérequis
- **Python 3.8+**
- **FFmpeg** : `brew install ffmpeg` (macOS) ou `apt install ffmpeg` (Linux)
- **ImageMagick** : `brew install imagemagick` (macOS)
- **Android Studio** (optionnel) : Pour transfert auto vers émulateur

### Installation

```bash
# Cloner le projet
git clone <repo>
cd content_automatisation

# Environnement virtuel
python3 -m venv venv
source venv/bin/activate # Windows: venv\Scripts\activate

# Dépendances
pip install -r requirements.txt

# Télécharger musiques libres (optionnel)
chmod +x scripts/download_music.sh
./scripts/download_music.sh
```

### Configuration Android (Optionnel)

Pour transférer automatiquement les vidéos vers votre émulateur Android :

```bash
# 1. Installer Android Studio et créer un émulateur

# 2. Configurer le transfert
python3 scripts/setup_android.py

# 3. Ou suivre le guide détaillé
# Voir ANDROID_SETUP.md
```

**Fonctionnalités Android:**
- Transfert automatique après génération
- Détection automatique de l'émulateur
- Support multi-émulateurs
- Démarrage automatique optionnel

---

## Utilisation

### Mode Script

```bash
# 1. Créer input.txt avec votre texte
echo "Silence is the most powerful force..." > input.txt

# 2. Générer la vidéo
python main.py

# 3. Vidéo créée dans output/ et transférée automatiquement vers Android (si activé)
# Résultat: output/final_video.mp4
```

### Mode API (Recommandé)

```bash
# Lancer le serveur
uvicorn api:app --reload --host 0.0.0.0 --port 6000

# Accessible sur http://localhost:6000
# Documentation auto: http://localhost:6000/docs
```

**Exemple de requête :**
```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Silence is power. While the weak talk, the strong observe.",
    "video_config": {
      "visual_theme": "stoicism",
      "num_images": 5,
      "enable_loop": true
    }
  }'
```

**Résultat :**
```json
{
  "job_id": "abc-123",
  "status": "pending",
  "progress": 0
}
```

**Vérifier le statut :**
```bash
curl "http://localhost:6000/status/abc-123"
```

**Télécharger la vidéo :**
```bash
curl "http://localhost:6000/video/abc-123" -o video.mp4
```

---

## Thèmes Visuels

Chaque thème adapte automatiquement les visuels pour créer une identité cohérente :

### Stoicism
**Usage :** Self-improvement masculin, philosophie
**Visuels :** Lions solitaires, océans dramatiques, statues antiques, guerriers
**Palette :** Sombre, noir, gris, bleu profond
**Viral sur :** TikTok masculin, YouTube self-help

### Nature
**Usage :** Mindfulness, méditation, bien-être
**Visuels :** Forêts, cascades, couchers de soleil, lacs paisibles
**Palette :** Vert, bleu, tons terreux

### Luxury
**Usage :** Entrepreneuriat, richesse, lifestyle
**Visuels :** Supercars, yachts, mansions, champagne, Rolex
**Palette :** Or, noir, blanc, argent
**Viral sur :** TikTok aspiration, Business content

### Motivation
**Usage :** Fitness, sport, achievement
**Visuels :** Gym, athlètes, boxeurs, coureurs, victoires
**Palette :** Orange, rouge, or
**Recommandé :** Utiliser `use_videos: true`

### Business
**Usage :** Corporate, leadership, entrepreneuriat
**Visuels :** Bureaux modernes, meetings, handshakes, gratte-ciels
**Palette :** Bleu, gris, professionnel

### Dark
**Usage :** Mystère, suspense, psychologie
**Visuels :** Brouillard, ombres, ville de nuit, bougies
**Palette :** Noir, gris foncé

### Minimalist
**Usage :** Productivité, tech, design
**Visuels :** Espaces épurés, géométrie, architecture moderne
**Palette :** Blanc, noir, minimal

---

## Configuration API

### VideoRequest (POST /generate)

```json
{
  "text": "Votre texte de narration (requis)",
  "voice": "en-US-ChristopherNeural",
  "language": "en",
  "keywords": ["power", "silence", "lion"],
  "subtitle_config": {
    "font_size": 95,
    "color": "white",
    "stroke_color": "black",
    "stroke_width": 4,
    "word_by_word": true
  },
  "video_config": {
    "visual_theme": "stoicism",
    "use_videos": false,
    "num_images": 5,
    "enable_loop": true,
    "loop_transition_duration": 1.5,
    "apply_ken_burns": true,
    "use_default_music": true,
    "background_music_volume": 0.1
  }
}
```

### Paramètres Clés

| Paramètre | Type | Défaut | Description |
|-----------|------|--------|-------------|
| `visual_theme` | string | `stoicism` | Thème visuel (stoicism, nature, luxury...) |
| `use_videos` | bool | `false` | Vidéos courtes au lieu d'images (plus viral) |
| `num_images` | int | `5` | Nombre de médias (1-20) |
| `enable_loop` | bool | `true` | Boucle parfaite fin→début |
| `keywords` | array | `null` | Force certains visuels (sinon extraction auto) |
| `voice` | string | `en-US-ChristopherNeural` | Voix TTS edge-tts |
| `language` | string | `en` | Langue pour extraction keywords (en/fr/es) |

### Voix Disponibles

| Langue | Voix | Code |
|--------|------|------|
| Anglais | Christopher (M) | `en-US-ChristopherNeural` |
| Anglais | Jenny (F) | `en-US-JennyNeural` |
| Anglais | Guy (M) | `en-US-GuyNeural` |
| Français | Henri (M) | `fr-FR-HenriNeural` |
| Français | Denise (F) | `fr-FR-DeniseNeural` |
| Espagnol | Alvaro (M) | `es-ES-AlvaroNeural` |
| Espagnol | Elvira (F) | `es-ES-ElviraNeural` |

[Liste complète: https://speech.microsoft.com/portal/voicegallery](https://speech.microsoft.com/portal/voicegallery)

---

## Structure du Projet

```
content_automatisation/
├── main.py # Point d'entrée script (74 lignes)
├── api.py # API REST FastAPI (250 lignes)
├── config.py # Configuration centrale
├── requirements.txt # Dépendances Python
│
├── modules/ # Architecture modulaire
│ ├── audio.py # TTS + Transcription Whisper
│ ├── keywords.py # Extraction mots-clés multilingue
│ ├── themes.py # 7 thèmes visuels + mapping
│ ├── music.py # Musique de fond
│ ├── media_download.py (TODO)
│ └── video_creation.py (TODO)
│
├── scripts/ # Utilitaires
│ └── download_music.sh
│
├── assets/ # Fichiers générés
│ ├── audio/ # Fichiers TTS
│ └── images/ # Images/vidéos téléchargées
│
├── music/ # Musiques de fond (cache)
├── output/ # Vidéos finales
└── fonts/ # Polices personnalisées (optionnel)
```

---

## Exemples d'Utilisation

### Exemple 1 : Stoïcisme avec Loop
```json
{
  "text": "The most powerful people never raise their voice. They speak once, and everyone listens. Silence is not weakness, it's control.",
  "voice": "en-US-ChristopherNeural",
  "video_config": {
    "visual_theme": "stoicism",
    "num_images": 5,
    "enable_loop": true
  }
}
```
**Résultat :** Lions, océans sombres, statues - boucle parfaite

### Exemple 2 : Fitness Motivation avec Vidéos
```json
{
  "text": "Every rep counts. Every drop of sweat matters. Pain is temporary, pride is forever.",
  "keywords": ["gym", "boxing", "athlete", "winner"],
  "video_config": {
    "visual_theme": "motivation",
    "use_videos": true,
    "num_images": 4
  },
  "subtitle_config": {
    "color": "orange",
    "font_size": 100
  }
}
```
**Résultat :** Vidéos courtes d'entraînement (plus viral!)

### Exemple 3 : Business Leadership
```json
{
  "text": "True leaders don't create followers. They create more leaders.",
  "video_config": {
    "visual_theme": "business",
    "use_default_music": true
  }
}
```

### Exemple 4 : Luxe Aspirational
```json
{
  "text": "Success is not an accident. While others sleep, you work.",
  "video_config": {
    "visual_theme": "luxury"
  },
  "subtitle_config": {
    "color": "gold"
  }
}
```
**Résultat :** Supercars, yachts, champagne

**Tous les exemples disponibles dans `/data/`** :
- `quick_start.json` - Exemples rapides
- `theme_*.json` - Un fichier par thème (7 thèmes)
- `advanced_features.json` - Fonctionnalités avancées
- `use_cases.json` - Cas d'usage par plateforme
- `multilingual.json` - Support FR, ES, DE...
- `tips.json` - Conseils et stratégies virales
- `curl_examples.json` - Commandes curl prêtes
- `index.json` - Index de tous les fichiers

---

## Stratégies Virales TikTok/Shorts

### Règle d'Or : Cohérence Visuelle
- Utilisez le **MÊME thème** pour toute votre chaîne
- Les viewers reconnaissent instantanément votre style
- Crée une identité forte = plus de followers

### Thèmes les Plus Viraux
1. **Stoicism** - Marche extrêmement fort pour contenu masculin
2. **Luxury** - Aspirational content = partages
3. **Motivation** - Toujours viral, surtout avec `use_videos: true`

### Images vs Vidéos

**Images (`use_videos: false`)** :
- Plus rapide à générer
- Moins de bande passante
- Effet Ken Burns pour mouvement
- Moins engageant

**Vidéos (`use_videos: true`)** :
- **Plus viral sur TikTok/Shorts**
- Mouvement naturel
- Meilleur watch time
- Téléchargement plus long

**Recommandation :** Utilisez vidéos pour fitness/motivation, images pour stoïcisme/business.

### Loop Perfect
- Toujours activer `enable_loop: true`
- La vidéo boucle sans coupure = watch time infini
- Algorithme TikTok favorise les vidéos qui bouclent

---

## Architecture Technique

### Modules

**config.py** : Configuration centrale (dimensions, chemins, constantes)

**modules/audio.py** :
- `generate_audio(text, voice)` : Génère MP3 avec edge-tts
- `transcribe_audio(path)` : Transcription avec Whisper

**modules/keywords.py** :
- `extract_keywords(text, num, lang)` : Extraction multilingue avec stop words

**modules/themes.py** :
- `VISUAL_THEMES` : 7 thèmes configurés
- `map_abstract_to_visual(keyword, theme)` : Mapping intelligent concept→visuel

**modules/music.py** :
- `get_free_background_music()` : 8 tracks Incompetech avec cache
- `get_music_from_url(url)` : Téléchargement avec cache MD5

### Évolution Prévue

Le code legacy (main_old.py) contient encore :
- Fonctions de téléchargement média
- Création vidéo avec MoviePy
- Génération sous-titres

**TODO :**
- Extraire dans `modules/media_download.py`
- Extraire dans `modules/video_creation.py`
- Supprimer main_old.py et api_old.py

---

## Troubleshooting

### Erreur FFmpeg
```
FileNotFoundError: ffmpeg not found
```
**Solution :** `brew install ffmpeg` (macOS) ou `apt install ffmpeg` (Linux)

### Erreur ImageMagick
```
ImageMagick not found
```
**Solution :** `brew install imagemagick`
Vérifier que `/opt/homebrew/bin/magick` existe

### Erreur SSL (macOS)
```
SSL: CERTIFICATE_VERIFY_FAILED
```
**Solution :** Déjà inclus dans le code (`ssl._create_unverified_context`)

### Images non pertinentes
- Utiliser `keywords` personnalisés dans la requête
- Changer de `visual_theme` selon votre niche
- Les thèmes mappent automatiquement les concepts abstraits

### Pas de musique
**Solution :**
```bash
./scripts/download_music.sh
```
Ou utiliser `background_music_url` dans la requête

---

## Déploiement Production

### Docker (Recommandé)
```dockerfile
FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    ffmpeg imagemagick

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Variables d'environnement
```bash
export API_PORT=6000
export MUSIC_CACHE_DIR=/data/music
export OUTPUT_DIR=/data/output
```

### Reverse Proxy (Nginx)
```nginx
location /api/ {
    proxy_pass http://localhost:6000/;
    proxy_set_header Host $host;
    client_max_body_size 100M;
}
```

---

## Performance

- **Génération vidéo** : 30-60s (selon longueur texte)
- **Téléchargement images** : ~5s par image
- **Téléchargement vidéos** : ~15s par vidéo
- **Transcription Whisper** : ~10s

**Optimisations possibles** :
- Cache Redis pour keywords
- CDN pour médias
- Queue Celery pour jobs massifs

---

## Contribution

Code propre et modulaire = facile d'ajouter des fonctionnalités !

**Ajouter un thème :**
1. Modifier `modules/themes.py`
2. Ajouter entrée dans `VISUAL_THEMES`
3. Ajouter mappings thématiques

**Ajouter une source de médias :**
1. Modifier `modules/media_download.py` (quand extrait)
2. Créer fonction `download_from_X()`
3. Ajouter fallback dans download_images()

---

## Licence

MIT License - Libre d'utilisation commerciale

---

## Crédits

**Musiques** : Kevin MacLeod (Incompetech) - CC BY 4.0
**TTS** : Microsoft Edge TTS
**Transcription** : OpenAI Whisper
**Vidéos** : Vimeo CDN (domaine public)
**Images** : LoremFlickr + Picsum Photos

---

## Auteur

**Josué Kouassi**
*ML Engineer & AI Engineer*

Email : josue.kouassi.ds@gmail.com

Pour questions/support : Voir le dossier `/data/` pour tous les exemples et cas d'usage.
