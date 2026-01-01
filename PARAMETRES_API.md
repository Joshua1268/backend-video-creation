# 📋 Documentation complète des paramètres API

## 🎯 Endpoint principal : POST /generate

### Structure de la requête

```json
{
  "text": "string (requis)",
  "voice": "string (optionnel)",
  "subtitle_config": { ... },
  "video_config": { ... }
}
```

---

## 📝 SUBTITLE_CONFIG - Configuration des sous-titres

### Paramètres disponibles

| Paramètre | Type | Défaut | Description |
|-----------|------|--------|-------------|
| `font` | string | "/System/Library/Fonts/Helvetica.ttc" | Chemin vers le fichier de police |
| `font_size` | int (20-200) | 90 | Taille de la police en pixels |
| `color` | string | "yellow" | Couleur du texte (nom ou #HEX) |
| `stroke_color` | string | "black" | Couleur de la bordure |
| `stroke_width` | int (0-10) | 3 | Épaisseur de la bordure en pixels |
| `position` | "top" \| "center" \| "bottom" | "center" | Position verticale |
| `position_y` | int | null | Position Y personnalisée (override position) |
| `bg_color` | string | null | Couleur de fond (optionnel) |
| `bg_opacity` | float (0.0-1.0) | 0.7 | Opacité du fond |
| `word_by_word` | boolean | true | Afficher mot par mot ou phrase complète |
| `max_words_per_line` | int (1-10) | 1 | Nombre max de mots par ligne |

### Exemples de configuration

#### Style TikTok classique (jaune avec bordure noire)
```json
{
  "subtitle_config": {
    "font_size": 90,
    "color": "yellow",
    "stroke_color": "black",
    "stroke_width": 3,
    "position": "center",
    "word_by_word": true
  }
}
```

#### Style moderne (blanc en bas avec fond)
```json
{
  "subtitle_config": {
    "font_size": 100,
    "color": "white",
    "stroke_color": "blue",
    "stroke_width": 4,
    "position": "bottom",
    "bg_color": "rgba(0,0,0,0.8)",
    "bg_opacity": 0.8,
    "word_by_word": true
  }
}
```

#### Style minimal (phrases complètes, sans bordure)
```json
{
  "subtitle_config": {
    "font_size": 75,
    "color": "white",
    "stroke_width": 0,
    "position": "bottom",
    "word_by_word": false
  }
}
```

#### Style coloré (couleurs HEX personnalisées)
```json
{
  "subtitle_config": {
    "font_size": 95,
    "color": "#FF1493",
    "stroke_color": "#4B0082",
    "stroke_width": 5,
    "position": "top",
    "word_by_word": true
  }
}
```

---

## 🎬 VIDEO_CONFIG - Configuration de la vidéo

### Paramètres disponibles

| Paramètre | Type | Défaut | Description |
|-----------|------|--------|-------------|
| `width` | int (720-4096) | 1080 | Largeur de la vidéo en pixels |
| `height` | int (720-4096) | 1920 | Hauteur de la vidéo en pixels |
| `fps` | int (15-60) | 30 | Images par seconde |
| `num_images` | int (1-20) | 5 | Nombre d'images à utiliser |
| `apply_ken_burns` | boolean | true | Appliquer l'effet de zoom Ken Burns |
| `background_music_volume` | float (0.0-1.0) | 0.1 | Volume de la musique de fond |

### Formats vidéo courants

#### YouTube Shorts / TikTok (9:16)
```json
{
  "video_config": {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "num_images": 5,
    "apply_ken_burns": true
  }
}
```

#### YouTube 1080p classique (16:9)
```json
{
  "video_config": {
    "width": 1920,
    "height": 1080,
    "fps": 60,
    "num_images": 5,
    "apply_ken_burns": false
  }
}
```

#### Instagram Reels (9:16)
```json
{
  "video_config": {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "num_images": 7
  }
}
```

---

## 🎤 VOIX DISPONIBLES

### Voix françaises (edge-tts)

| Voix | Genre | Style |
|------|-------|-------|
| `fr-FR-HenriNeural` | Homme | Général, amical |
| `fr-FR-DeniseNeural` | Femme | Général, amical |
| `fr-FR-EloiseNeural` | Femme | Général, amical |
| `fr-FR-RemyMultilingualNeural` | Homme | Multilingue |
| `fr-FR-VivienneMultilingualNeural` | Femme | Multilingue |

### Exemple
```json
{
  "voice": "fr-FR-DeniseNeural"
}
```

---

## 🎨 COULEURS SUPPORTÉES

### Noms de couleurs
- `white`, `black`, `yellow`, `red`, `blue`, `green`
- `cyan`, `magenta`, `orange`, `pink`, `purple`, `gold`
- Etc. (tous les noms CSS standards)

### Couleurs HEX
```json
{
  "color": "#FFD700",
  "stroke_color": "#000000"
}
```

### Couleurs RGBA (avec transparence)
```json
{
  "bg_color": "rgba(0, 0, 0, 0.8)"
}
```

---

## 📍 POSITIONNEMENT DES SOUS-TITRES

### Positions prédéfinies
- `"top"` : Haut de l'écran (1/6 de la hauteur)
- `"center"` : Centre de l'écran
- `"bottom"` : Bas de l'écran (3/4 de la hauteur)

### Position personnalisée (pixels)
```json
{
  "subtitle_config": {
    "position_y": 1500
  }
}
```

---

## 🔄 EXEMPLES COMPLETS

### Exemple 1 : Vidéo TikTok virale
```json
{
  "text": "Saviez-vous que les dauphins dorment avec un seul œil fermé ? Ces créatures incroyables peuvent maintenir la moitié de leur cerveau éveillée !",
  "voice": "fr-FR-HenriNeural",
  "subtitle_config": {
    "font_size": 95,
    "color": "yellow",
    "stroke_color": "black",
    "stroke_width": 4,
    "position": "center",
    "word_by_word": true
  },
  "video_config": {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "num_images": 6,
    "apply_ken_burns": true,
    "background_music_volume": 0.15
  }
}
```

### Exemple 2 : Style documentaire
```json
{
  "text": "Les océans abritent une biodiversité incroyable.",
  "voice": "fr-FR-DeniseNeural",
  "subtitle_config": {
    "font_size": 80,
    "color": "white",
    "stroke_color": "darkblue",
    "stroke_width": 3,
    "position": "bottom",
    "bg_color": "rgba(0, 0, 0, 0.7)",
    "bg_opacity": 0.7,
    "word_by_word": false
  },
  "video_config": {
    "width": 1920,
    "height": 1080,
    "fps": 24,
    "num_images": 8,
    "apply_ken_burns": true,
    "background_music_volume": 0.05
  }
}
```

### Exemple 3 : Style moderne et coloré
```json
{
  "text": "Découvrez les secrets de l'intelligence artificielle.",
  "voice": "fr-FR-EloiseNeural",
  "subtitle_config": {
    "font_size": 110,
    "color": "#00FFFF",
    "stroke_color": "#FF00FF",
    "stroke_width": 5,
    "position": "top",
    "word_by_word": true
  },
  "video_config": {
    "width": 1080,
    "height": 1920,
    "fps": 60,
    "num_images": 10,
    "apply_ken_burns": false
  }
}
```

---

## 🧪 TESTER L'API

### Avec curl
```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Votre texte ici",
    "subtitle_config": {
      "font_size": 100,
      "color": "white",
      "position": "bottom"
    }
  }'
```

### Avec n8n (HTTP Request node)
```json
{
  "method": "POST",
  "url": "http://localhost:8000/generate",
  "body": {
    "text": "{{ $json.text }}",
    "subtitle_config": {
      "font_size": 90,
      "color": "yellow",
      "position": "center"
    },
    "video_config": {
      "num_images": 5
    }
  }
}
```

---

## 📊 WORKFLOW COMPLET

1. **Envoyer la requête** : `POST /generate`
2. **Récupérer le job_id** dans la réponse
3. **Vérifier le statut** : `GET /status/{job_id}`
4. **Télécharger la vidéo** : `GET /video/{job_id}` quand status = "completed"

---

## ⚠️ LIMITES ET CONTRAINTES

- Taille du texte : minimum 10 caractères
- Taille de police : 20-200 pixels
- Dimensions vidéo : 720-4096 pixels
- FPS : 15-60 images/seconde
- Nombre d'images : 1-20
- Volume musique : 0.0-1.0
- Épaisseur bordure : 0-10 pixels

---

## 💡 CONSEILS

1. **Pour TikTok/Shorts** : Utilisez word_by_word=true, position="center"
2. **Pour documentaires** : word_by_word=false, position="bottom", avec bg_color
3. **Lisibilité** : stroke_width >= 3 pour texte clair sur toutes images
4. **Performances** : Moins d'images = génération plus rapide
5. **Musique** : Volume recommandé 0.05-0.15 pour ne pas couvrir la voix
