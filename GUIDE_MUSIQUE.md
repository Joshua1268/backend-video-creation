# 🎵 Guide Complet : Musique de Fond pour Vidéos

## 🎯 3 Méthodes pour ajouter de la musique

### Méthode 1 : Upload via API (Recommandé pour n8n)

```bash
# 1. Uploader la musique
curl -X POST http://localhost:8000/upload-music \
  -F "file=@ma_musique.mp3"

# 2. Vérifier qu'elle est bien uploadée
curl http://localhost:8000/music-list

# 3. Renommer en background.mp3 (optionnel)
mv music/ma_musique.mp3 music/background.mp3
```

**Workflow n8n :**
```
1. HTTP Request → POST /upload-music
   - Method: POST
   - Body Type: Form-Data
   - Field: file = {{ $binary.data }}

2. HTTP Request → POST /generate
   - Body: {"text": "Mon texte"}
```

---

### Méthode 2 : URL directe (Le plus flexible)

Passez directement l'URL dans la requête :

```json
{
  "text": "Les dauphins sont incroyables",
  "video_config": {
    "background_music_url": "https://www.bensound.com/bensound-music/bensound-sunny.mp3",
    "background_music_volume": 0.12
  }
}
```

**Workflow n8n :**
```json
{
  "method": "POST",
  "url": "http://localhost:8000/generate",
  "body": {
    "text": "{{ $json.text }}",
    "video_config": {
      "background_music_url": "https://www.bensound.com/bensound-music/bensound-sunny.mp3",
      "background_music_volume": 0.1
    }
  }
}
```

---

### Méthode 3 : Musique automatique (Le plus simple)

```json
{
  "text": "Mon contenu vidéo",
  "video_config": {
    "use_default_music": true,
    "background_music_volume": 0.15
  }
}
```

L'API téléchargera automatiquement une musique libre de droits aléatoire (Bensound).

---

## 🎵 Musiques libres de droits recommandées

### URLs directes (Bensound - Creative Commons)

```javascript
// Pour vidéos énergiques/virales
"https://www.bensound.com/bensound-music/bensound-sunny.mp3"
"https://www.bensound.com/bensound-music/bensound-ukulele.mp3"
"https://www.bensound.com/bensound-music/bensound-summer.mp3"

// Pour vidéos éducatives
"https://www.bensound.com/bensound-music/bensound-creativeminds.mp3"
"https://www.bensound.com/bensound-music/bensound-inspire.mp3"

// Pour vidéos calmes/nature
"https://www.bensound.com/bensound-music/bensound-acousticbreeze.mp3"
"https://www.bensound.com/bensound-music/bensound-relaxing.mp3"
```

---

## 📥 Téléchargement rapide

### Script automatique

```bash
./download_music.sh
```

Choisissez :
- Option 1 : Toutes les musiques (7 fichiers)
- Option 2 : Musiques joyeuses (4 fichiers)
- Option 3 : Musiques calmes (3 fichiers)
- Option 4 : Musiques modernes (3 fichiers)
- Option 5 : Une musique spécifique

### Manuel (avec curl)

```bash
# Sunny (Énergique, parfait pour TikTok)
curl -L -o music/background.mp3 \
  "https://www.bensound.com/bensound-music/bensound-sunny.mp3"

# Ukulele (Joyeux, friendly)
curl -L -o music/ukulele.mp3 \
  "https://www.bensound.com/bensound-music/bensound-ukulele.mp3"
```

---

## 🔌 Exemples n8n complets

### Exemple 1 : Vidéo avec musique uploadée

```json
{
  "nodes": [
    {
      "name": "Upload Musique",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "method": "POST",
        "url": "http://localhost:8000/upload-music",
        "sendBinaryData": true,
        "binaryPropertyName": "file"
      }
    },
    {
      "name": "Générer Vidéo",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "method": "POST",
        "url": "http://localhost:8000/generate",
        "jsonParameters": true,
        "bodyParametersJson": {
          "text": "{{ $json.text }}",
          "video_config": {
            "background_music_volume": 0.1
          }
        }
      }
    }
  ]
}
```

### Exemple 2 : Vidéo avec URL de musique

```json
{
  "method": "POST",
  "url": "http://localhost:8000/generate",
  "body": {
    "text": "Saviez-vous que les dauphins dorment avec un œil ouvert ?",
    "video_config": {
      "background_music_url": "https://www.bensound.com/bensound-music/bensound-sunny.mp3",
      "background_music_volume": 0.12,
      "num_images": 6
    },
    "subtitle_config": {
      "color": "yellow",
      "font_size": 95,
      "position": "center"
    }
  }
}
```

### Exemple 3 : Musique aléatoire automatique

```json
{
  "method": "POST",
  "url": "http://localhost:8000/generate",
  "body": {
    "text": "{{ $json.text }}",
    "video_config": {
      "use_default_music": true,
      "background_music_volume": 0.15
    }
  }
}
```

### Exemple 4 : Batch avec différentes musiques

```json
{
  "nodes": [
    {
      "name": "Google Sheets",
      "type": "n8n-nodes-base.googleSheets",
      "parameters": {
        "operation": "read"
      }
    },
    {
      "name": "Loop",
      "type": "n8n-nodes-base.splitInBatches"
    },
    {
      "name": "Générer Vidéo",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "method": "POST",
        "url": "http://localhost:8000/generate",
        "jsonParameters": true,
        "bodyParametersJson": {
          "text": "{{ $json.text }}",
          "video_config": {
            "background_music_url": "{{ $json.music_url }}",
            "background_music_volume": 0.1
          }
        }
      }
    }
  ]
}
```

---

## 🎚️ Réglage du volume

### Volumes recommandés

| Type de vidéo | Volume recommandé | Notes |
|---------------|-------------------|-------|
| Faits viraux | 0.08 - 0.12 | Voix claire prioritaire |
| Documentaire | 0.05 - 0.10 | Voix très prioritaire |
| Lifestyle | 0.12 - 0.18 | Ambiance importante |
| Tutoriel | 0.05 - 0.08 | Concentration maximale |
| Montage dynamique | 0.15 - 0.25 | Musique plus présente |

### Test de volume

```bash
# Test avec volume bas
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Test de volume",
    "video_config": {
      "use_default_music": true,
      "background_music_volume": 0.05
    }
  }'

# Test avec volume moyen
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Test de volume",
    "video_config": {
      "use_default_music": true,
      "background_music_volume": 0.15
    }
  }'
```

---

## ⚖️ Licences et attribution

### Bensound (Creative Commons BY 4.0)

Attribution requise dans la description :
```
Music from https://www.bensound.com
License: https://www.bensound.com/licensing
```

### Autres sources

- **YouTube Audio Library** : Vérifier chaque piste
- **Pixabay** : Pas d'attribution requise
- **Incompetech** : Attribution requise

---

## 🚨 Résolution de problèmes

### La musique ne s'ajoute pas

1. Vérifier que le fichier existe :
```bash
ls -lh music/
```

2. Tester l'upload :
```bash
curl -X POST http://localhost:8000/upload-music \
  -F "file=@music/test.mp3"
```

3. Vérifier les logs de l'API

### Le volume est trop fort/faible

Ajuster le paramètre `background_music_volume` :
- Trop fort : Réduire à 0.05 - 0.08
- Trop faible : Augmenter à 0.15 - 0.20

### La musique se coupe

La musique est automatiquement bouclée. Si elle se coupe :
- Vérifier que le fichier n'est pas corrompu
- Télécharger à nouveau depuis la source

---

## 💡 Conseils pro

1. **Cohérence** : Utilisez la même musique pour une série de vidéos
2. **Durée** : Choisir des musiques d'au moins 2 minutes
3. **Genre** : Éviter musiques avec paroles fortes
4. **Qualité** : MP3 à 128-192 kbps suffisant
5. **Stockage** : Conserver vos musiques favorites dans `/music/`

---

## 📊 Endpoints API musique

```bash
# Lister les musiques
GET /music-list

# Uploader une musique
POST /upload-music

# Supprimer une musique
DELETE /music/{filename}
```

---

## 🎯 Workflow complet recommandé

```
1. Télécharger 3-5 musiques avec download_music.sh
2. Les renommer selon leur style (energique.mp3, calme.mp3, etc.)
3. Dans n8n, mapper le style de vidéo → URL de musique
4. Utiliser background_music_url pour chaque génération
5. Volume par défaut à 0.1 (ajuster selon feedback)
```
