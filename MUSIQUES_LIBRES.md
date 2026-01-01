# 🎵 Sources de Musiques Libres de Droits pour Vidéos

## 📚 Bibliothèques de musiques gratuites

### 1. **Bensound** (Recommandé)
- **URL** : https://www.bensound.com
- **Licence** : Creative Commons (attribution requise)
- **Format** : MP3
- **Qualité** : Excellente
- **Types** : Ukulele, Jazz, Hip-Hop, Rock, etc.

### 2. **YouTube Audio Library**
- **URL** : https://www.youtube.com/audiolibrary
- **Licence** : Libre (sans attribution pour certaines)
- **Format** : MP3
- **Qualité** : Très bonne
- **Types** : Tous genres

### 3. **Free Music Archive**
- **URL** : https://freemusicarchive.org
- **Licence** : Variable (CC BY, CC0, etc.)
- **Format** : MP3, FLAC
- **Qualité** : Excellente
- **Types** : Tous genres

### 4. **Incompetech (Kevin MacLeod)**
- **URL** : https://incompetech.com
- **Licence** : Creative Commons BY 4.0
- **Format** : MP3
- **Qualité** : Très bonne
- **Types** : Cinématique, Ambiant, Électronique

### 5. **Pixabay Music**
- **URL** : https://pixabay.com/music
- **Licence** : Pixabay License (libre)
- **Format** : MP3
- **Qualité** : Bonne
- **Types** : Ambiant, Beats, Classique

### 6. **SoundCloud (avec filtres CC)**
- **URL** : https://soundcloud.com/search/sounds?filter.license=to_share
- **Licence** : Creative Commons
- **Format** : Streaming + téléchargement
- **Qualité** : Variable
- **Types** : Tous genres

---

## 🔌 Utilisation avec l'API

### Option 1 : Upload d'un fichier musical

```bash
curl -X POST http://localhost:8000/upload-music \
  -F "file=@ma_musique.mp3"
```

Puis renommez le fichier en `background.mp3` ou utilisez-le directement.

### Option 2 : URL directe dans la requête

```json
{
  "text": "Mon texte",
  "video_config": {
    "background_music_url": "https://www.bensound.com/bensound-music/bensound-sunny.mp3",
    "background_music_volume": 0.1
  }
}
```

### Option 3 : Musique libre de droits automatique

```json
{
  "text": "Mon texte",
  "video_config": {
    "use_default_music": true,
    "background_music_volume": 0.15
  }
}
```

---

## 📥 Téléchargement manuel

### Bensound - Musiques populaires

```bash
# Ukulele (Joyeux, Léger)
curl -O https://www.bensound.com/bensound-music/bensound-ukulele.mp3

# Sunny (Énergique, Positif)
curl -O https://www.bensound.com/bensound-music/bensound-sunny.mp3

# Creative Minds (Moderne, Dynamique)
curl -O https://www.bensound.com/bensound-music/bensound-creativeminds.mp3

# Acoustic Breeze (Calme, Acoustique)
curl -O https://www.bensound.com/bensound-music/bensound-acousticbreeze.mp3

# Summer (Joyeux, Été)
curl -O https://www.bensound.com/bensound-music/bensound-summer.mp3
```

Placez les fichiers dans le dossier `/music/` et renommez-les en `background.mp3`.

---

## 🎯 Musiques recommandées par type de vidéo

### Vidéos éducatives / Faits intéressants
- **Creative Minds** (Bensound)
- **Inspiring** (Bensound)
- **Happy Rock** (Bensound)

### Vidéos lifestyle / Voyages
- **Summer** (Bensound)
- **Sunny** (Bensound)
- **Acoustic Breeze** (Bensound)

### Vidéos motivationnelles
- **Epic** (Bensound)
- **Inspiring** (Bensound)
- **Extreme Action** (Bensound)

### Vidéos détente / Nature
- **Relaxing** (Bensound)
- **Slow Motion** (Bensound)
- **Sweet** (Bensound)

### Vidéos tech / Innovation
- **Dubstep** (Bensound)
- **Energy** (Bensound)
- **Sci-Fi** (Bensound)

---

## ⚖️ Licences et attribution

### Creative Commons BY 4.0 (Bensound, Incompetech)
Attribution requise :
```
Musique : [Nom du morceau] par [Artiste]
Source : [URL]
Licence : Creative Commons BY 4.0
```

### CC0 (Domaine public)
Aucune attribution requise, libre d'utilisation.

### Pixabay License
Libre d'utilisation, pas d'attribution obligatoire.

---

## 🔧 Endpoints API disponibles

### Lister les musiques uploadées
```bash
GET http://localhost:8000/music-list
```

### Uploader une musique
```bash
POST http://localhost:8000/upload-music
Content-Type: multipart/form-data
File: ma_musique.mp3
```

### Supprimer une musique
```bash
DELETE http://localhost:8000/music/{filename}
```

---

## 💡 Conseils

1. **Volume optimal** : 0.05 - 0.15 pour ne pas couvrir la voix
2. **Durée** : La musique sera bouclée automatiquement
3. **Format** : MP3 recommandé (bon compromis qualité/taille)
4. **Bitrate** : 128-192 kbps suffisant pour vidéo
5. **Éviter** : Musiques avec paroles (conflit avec narration)

---

## 🎵 Exemples de musiques testées

### Liste intégrée dans l'API (use_default_music: true)

1. **Creative Minds** - Moderne, dynamique, upbeat
2. **Ukulele** - Joyeux, léger, friendly
3. **Sunny** - Énergique, positif, estival

Ces musiques sont téléchargées automatiquement quand `use_default_music: true`.

---

## 🚨 À éviter

❌ Musiques protégées par copyright (Spotify, Apple Music, etc.)
❌ Musiques avec paroles fortes (interfère avec narration)
❌ Musiques trop volumineuses (>10 Mo)
❌ Formats exotiques (utiliser MP3/WAV)

---

## 📞 Support

Pour ajouter d'autres sources de musiques libres, modifier le fichier `main.py` :
```python
free_music_sources = [
    {
        "name": "Ma Musique",
        "url": "https://example.com/music.mp3"
    }
]
```
