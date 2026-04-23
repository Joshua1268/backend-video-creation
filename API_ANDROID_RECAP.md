# 🚀 API + Android Transfer - Récapitulatif

## ✅ Ce qui a été ajouté à l'API

### 📦 Fonctionnalités

1. **Paramètres Android dans VideoConfig**
   - `android_transfer`: Activer/désactiver (override .env)
   - `android_emulator`: Nom de l'émulateur cible
   - `android_destination`: Dossier sur Android

2. **Transfert automatique après génération**
   - Respecte la config `.env` par défaut
   - Override possible par requête
   - Gestion d'erreurs gracieuse
   - Messages de statut détaillés

3. **Endpoint d'information**
   - `GET /` affiche la config Android active

### 📋 Utilisation

#### Mode par défaut (selon .env)

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your text here",
    "video_config": {
      "visual_theme": "stoicism"
    }
  }'
```

Le transfert se fait automatiquement si `ANDROID_AUTO_TRANSFER=true` dans `.env`.

#### Forcer le transfert

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your text here",
    "video_config": {
      "android_transfer": true
    }
  }'
```

#### Désactiver le transfert

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your text here",
    "video_config": {
      "android_transfer": false
    }
  }'
```

#### Configuration complète

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your text here",
    "video_config": {
      "visual_theme": "stoicism",
      "android_transfer": true,
      "android_emulator": "Pixel_7_API_34",
      "android_destination": "/sdcard/DCIM/MyVideos/"
    }
  }'
```

## 🎯 Workflow Complet

### 1. Démarrer l'émulateur

```bash
# Via Android Studio ou:
~/Library/Android/sdk/emulator/emulator -avd Pixel_7_API_34 &
```

### 2. Lancer l'API

```bash
uvicorn api:app --reload --host 0.0.0.0 --port 6000
```

### 3. Générer des vidéos

```bash
# Via curl
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text", "video_config": {"android_transfer": true}}'

# Via Python
python3 example_api_android.py

# Via l'interface Swagger
# Ouvrir: http://localhost:6000/docs
```

### 4. Vérifier dans l'émulateur

- Ouvrir la **Galerie** ou **Google Photos**
- Les vidéos sont dans l'album configuré (ex: ContentAuto)

## 📊 Messages de Statut

Lors du traitement avec Android Transfer activé:

```json
{
  "job_id": "abc-123",
  "status": "processing",
  "progress": 80,
  "message": "Montage vidéo..."
}

↓

{
  "job_id": "abc-123",
  "status": "processing",
  "progress": 95,
  "message": "Transfert vers Android..."
}

↓

{
  "job_id": "abc-123",
  "status": "completed",
  "progress": 100,
  "message": "Vidéo créée et transférée vers Android!"
}
```

## 🔧 Configuration Recommandée

### .env optimal pour API

```env
# API toujours avec transfert auto
ANDROID_AUTO_TRANSFER=true
ANDROID_EMULATOR_NAME=Pixel_7_API_34
ANDROID_DESTINATION=/sdcard/DCIM/ApiContent/
ANDROID_AUTO_START_EMULATOR=false
```

### Cas d'usage

#### Automation n8n/Zapier

1. Webhook reçoit du texte
2. Appelle l'API avec `android_transfer: true`
3. Vidéo générée et transférée automatiquement
4. Notification de succès

#### Génération batch

```bash
# Script bash
for text in "${TEXTS[@]}"; do
  curl -X POST "http://localhost:6000/generate" \
    -H "Content-Type: application/json" \
    -d "{\"text\": \"$text\", \"video_config\": {\"android_transfer\": true}}"
  sleep 2
done
```

#### Python automation

```python
import requests

texts = ["Text 1", "Text 2", "Text 3"]

for text in texts:
    response = requests.post("http://localhost:6000/generate", json={
        "text": text,
        "video_config": {"android_transfer": True}
    })
    print(f"Job: {response.json()['job_id']}")
```

## 🎨 Exemples par Thème

### Stoïcisme

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Silence is power. The wise speak only when necessary.",
    "voice": "en-US-ChristopherNeural",
    "video_config": {
      "visual_theme": "stoicism",
      "use_videos": false,
      "android_transfer": true
    }
  }'
```

### Nature

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "The forest speaks to those who listen with their heart.",
    "video_config": {
      "visual_theme": "nature",
      "use_videos": true,
      "android_transfer": true
    }
  }'
```

### Luxury

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Success is not given. It is earned through dedication.",
    "voice": "en-US-GuyNeural",
    "video_config": {
      "visual_theme": "luxury",
      "use_videos": true,
      "android_transfer": true
    }
  }'
```

## 📱 Avantages API + Android

### ✅ Workflow Ultra-Efficace

1. **API en arrière-plan** (daemon)
2. **Émulateur toujours ouvert**
3. **Génération par API** (curl, Python, n8n...)
4. **Transfert automatique instantané**
5. **Poster directement** depuis l'émulateur

### ✅ Automation Complète

- Webhooks → API → Vidéo → Android → Poster
- Aucune intervention manuelle
- Scalable (batch de vidéos)

### ✅ Flexibilité

- Config globale (.env) OU par requête
- Support multi-émulateurs
- Destinations multiples

## 🧪 Test Rapide

```bash
# 1. Vérifier l'API
curl http://localhost:6000/ | jq

# 2. Créer une vidéo
JOB_ID=$(curl -s -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{"text": "Test Android", "video_config": {"android_transfer": true}}' \
  | jq -r '.job_id')

echo "Job ID: $JOB_ID"

# 3. Suivre la progression
while true; do
  STATUS=$(curl -s "http://localhost:6000/status/$JOB_ID" | jq -r '.message')
  echo "$STATUS"
  sleep 2
done

# 4. Vérifier sur Android
adb shell ls -la /sdcard/DCIM/ContentAuto/
```

## 📚 Documentation

- **Exemples curl/Python**: [API_ANDROID_EXAMPLES.md](API_ANDROID_EXAMPLES.md)
- **Script Python**: [example_api_android.py](example_api_android.py)
- **API Swagger**: http://localhost:6000/docs
- **Setup Android**: [ANDROID_SETUP.md](ANDROID_SETUP.md)

## 🎉 Résumé

**Avant:**
1. Appeler l'API
2. Attendre la vidéo
3. Télécharger
4. Transférer manuellement vers Android
5. Poster

**Maintenant:**
1. Appeler l'API avec `android_transfer: true`
2. ✨ **C'est tout!** La vidéo est dans l'émulateur!
3. Poster

---

**🚀 Workflow de création de contenu entièrement automatisé!**
