# Exemples d'utilisation de l'API avec transfert Android

## 📱 Transfert Android via API

### Utilisation par défaut (selon .env)

La configuration `.env` est respectée automatiquement :

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Silence is the most powerful force in the universe.",
    "video_config": {
      "visual_theme": "stoicism",
      "use_videos": false
    }
  }'
```

Si `ANDROID_AUTO_TRANSFER=true` dans `.env`, la vidéo sera automatiquement transférée.

---

### Forcer le transfert Android

Pour forcer le transfert même si désactivé dans `.env` :

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Silence is the most powerful force in the universe.",
    "video_config": {
      "visual_theme": "stoicism",
      "android_transfer": true
    }
  }'
```

---

### Désactiver le transfert Android

Pour désactiver le transfert même si activé dans `.env` :

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Silence is the most powerful force in the universe.",
    "video_config": {
      "visual_theme": "stoicism",
      "android_transfer": false
    }
  }'
```

---

### Spécifier un émulateur et destination

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Silence is the most powerful force in the universe.",
    "video_config": {
      "visual_theme": "stoicism",
      "android_transfer": true,
      "android_emulator": "Pixel_7_API_34",
      "android_destination": "/sdcard/Movies/MyVideos/"
    }
  }'
```

---

## 📊 Vérifier le statut avec transfert Android

```bash
# 1. Créer une vidéo
JOB_ID=$(curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Silence is the most powerful force.",
    "video_config": {"android_transfer": true}
  }' | jq -r '.job_id')

echo "Job ID: $JOB_ID"

# 2. Vérifier le statut
curl "http://localhost:6000/status/$JOB_ID" | jq

# Vous verrez:
# {
#   "status": "completed",
#   "progress": 100,
#   "message": "Vidéo créée et transférée vers Android!"
# }
```

---

## 🔧 Configuration de l'API

### Vérifier la config Android de l'API

```bash
curl http://localhost:6000/ | jq '.android'

# Résultat:
# {
#   "enabled": true,
#   "emulator": "Pixel_7_API_34",
#   "destination": "/sdcard/DCIM/ContentAuto/"
# }
```

---

## 📋 Exemples Complets

### Exemple 1: Vidéo nature avec transfert

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "The forest whispers ancient wisdom to those who listen.",
    "voice": "en-US-ChristopherNeural",
    "video_config": {
      "visual_theme": "nature",
      "use_videos": false,
      "num_images": 6,
      "android_transfer": true
    }
  }' | jq
```

### Exemple 2: Vidéo luxury avec émulateur spécifique

```bash
curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Success is not given, it is earned.",
    "voice": "en-US-GuyNeural",
    "video_config": {
      "visual_theme": "luxury",
      "use_videos": true,
      "num_images": 5,
      "android_transfer": true,
      "android_emulator": "Pixel_7_API_34",
      "android_destination": "/sdcard/DCIM/LuxuryContent/"
    }
  }' | jq
```

### Exemple 3: Génération batch (plusieurs vidéos)

```bash
#!/bin/bash

# Liste de textes à générer
TEXTS=(
  "Silence speaks louder than words"
  "Discipline equals freedom"
  "The obstacle is the way"
)

# Générer et transférer automatiquement
for TEXT in "${TEXTS[@]}"; do
  echo "Génération: $TEXT"
  
  JOB_ID=$(curl -s -X POST "http://localhost:6000/generate" \
    -H "Content-Type: application/json" \
    -d "{
      \"text\": \"$TEXT\",
      \"video_config\": {
        \"visual_theme\": \"stoicism\",
        \"android_transfer\": true
      }
    }" | jq -r '.job_id')
  
  echo "Job ID: $JOB_ID"
  
  # Attendre la fin
  while true; do
    STATUS=$(curl -s "http://localhost:6000/status/$JOB_ID" | jq -r '.status')
    PROGRESS=$(curl -s "http://localhost:6000/status/$JOB_ID" | jq -r '.progress')
    
    echo "  Status: $STATUS ($PROGRESS%)"
    
    if [ "$STATUS" = "completed" ] || [ "$STATUS" = "failed" ]; then
      break
    fi
    
    sleep 5
  done
  
  echo "✅ Terminé!"
  echo ""
done

echo "🎉 Toutes les vidéos sont générées et transférées!"
```

---

## 🐍 Python avec requests

```python
import requests
import time
import json

API_URL = "http://localhost:6000"

def generate_video_with_android(text, theme="stoicism", transfer=True):
    """Génère une vidéo et la transfère vers Android."""
    
    payload = {
        "text": text,
        "video_config": {
            "visual_theme": theme,
            "android_transfer": transfer
        }
    }
    
    # Créer le job
    response = requests.post(f"{API_URL}/generate", json=payload)
    job_data = response.json()
    job_id = job_data["job_id"]
    
    print(f"Job créé: {job_id}")
    
    # Attendre la fin
    while True:
        status_response = requests.get(f"{API_URL}/status/{job_id}")
        status_data = status_response.json()
        
        status = status_data["status"]
        progress = status_data["progress"]
        message = status_data["message"]
        
        print(f"  [{progress}%] {message}")
        
        if status == "completed":
            print(f"✅ {status_data['message']}")
            return job_id, status_data["video_url"]
        
        elif status == "failed":
            print(f"❌ Erreur: {status_data.get('error')}")
            return None, None
        
        time.sleep(3)

# Exemple d'utilisation
if __name__ == "__main__":
    texts = [
        "Silence is power",
        "Discipline is freedom",
        "The obstacle is the way"
    ]
    
    for text in texts:
        print(f"\n📹 Génération: {text}")
        job_id, video_url = generate_video_with_android(text)
        
        if video_url:
            print(f"📱 Vidéo disponible dans l'émulateur!")
            print(f"🔗 URL: {API_URL}{video_url}")
```

---

## 🎯 Cas d'Usage

### 1. Automation n8n/Zapier

Dans votre workflow n8n :

```json
{
  "method": "POST",
  "url": "http://localhost:6000/generate",
  "headers": {
    "Content-Type": "application/json"
  },
  "body": {
    "text": "{{$json.text}}",
    "video_config": {
      "visual_theme": "stoicism",
      "android_transfer": true
    }
  }
}
```

### 2. Génération planifiée (cron)

```bash
# crontab -e
# Générer une vidéo chaque jour à 8h
0 8 * * * curl -X POST "http://localhost:6000/generate" \
  -H "Content-Type: application/json" \
  -d '{"text": "Daily motivation quote", "video_config": {"android_transfer": true}}'
```

### 3. Webhook depuis Discord/Slack

Répondre automatiquement à un message avec une vidéo générée et transférée.

---

## ⚙️ Configuration Recommandée

Pour API + Android optimal :

```env
# .env
ANDROID_AUTO_TRANSFER=true
ANDROID_EMULATOR_NAME=Pixel_7_API_34
ANDROID_DESTINATION=/sdcard/DCIM/AutoContent/
ANDROID_AUTO_START_EMULATOR=false
```

Puis démarrer l'API :

```bash
# Démarrer l'émulateur une fois
# (Via Android Studio)

# Lancer l'API
uvicorn api:app --reload --host 0.0.0.0 --port 6000
```

---

## 📝 Notes

- **Performance** : Le transfert ajoute ~1-2 secondes au job
- **Émulateur** : Doit être démarré avant (ou activer `ANDROID_AUTO_START_EMULATOR`)
- **Override** : Les paramètres dans la requête remplacent le `.env`
- **Batch** : Plusieurs vidéos peuvent être générées en parallèle

---

**Documentation API complète** : http://localhost:6000/docs (FastAPI Swagger)
