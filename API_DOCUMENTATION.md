# 🚀 API Backend pour n8n - Documentation

## Installation des dépendances API

```bash
pip install fastapi uvicorn python-multipart
```

## Lancer l'API

```bash
# Méthode 1 : Directement
python api.py

# Méthode 2 : Avec uvicorn
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

L'API sera disponible sur : **http://localhost:8000**

## 📚 Documentation interactive

- **Swagger UI** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc

## 🔌 Endpoints disponibles

### 1. POST `/generate` - Créer une vidéo

**Body JSON :**
```json
{
  "text": "Saviez-vous que les dauphins dorment avec un seul œil fermé ?",
  "voice": "fr-FR-HenriNeural",
  "num_images": 5
}
```

**Réponse :**
```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "pending",
  "progress": 0,
  "message": "Job créé, en attente de traitement...",
  "video_url": null,
  "created_at": "2025-12-31T10:30:00"
}
```

### 2. GET `/status/{job_id}` - Vérifier le statut

**Exemple :**
```bash
curl http://localhost:8000/status/123e4567-e89b-12d3-a456-426614174000
```

**Réponse :**
```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "processing",
  "progress": 60,
  "message": "Transcription de l'audio...",
  "video_url": null
}
```

### 3. GET `/video/{job_id}` - Télécharger la vidéo

**Exemple :**
```bash
curl http://localhost:8000/video/123e4567-e89b-12d3-a456-426614174000 -o video.mp4
```

### 4. POST `/generate-from-file` - Upload fichier texte

**Exemple avec curl :**
```bash
curl -X POST http://localhost:8000/generate-from-file \
  -F "file=@input.txt"
```

### 5. GET `/jobs` - Liste tous les jobs

**Exemple :**
```bash
curl http://localhost:8000/jobs
```

### 6. DELETE `/job/{job_id}` - Supprimer un job

**Exemple :**
```bash
curl -X DELETE http://localhost:8000/job/123e4567-e89b-12d3-a456-426614174000
```

## 🔄 Intégration n8n

### Workflow simple

1. **HTTP Request** (POST) → `/generate`
   ```json
   {
     "text": "{{ $json.text }}",
     "voice": "fr-FR-HenriNeural",
     "num_images": 5
   }
   ```

2. **Wait** → Attendre 10 secondes

3. **HTTP Request** (GET) → `/status/{{ $json.job_id }}`

4. **IF Node** → Vérifier si `status == "completed"`

5. **HTTP Request** (GET) → `/video/{{ $json.job_id }}`
   - Option : `Response Format = File`

### Import du workflow exemple

Le fichier `n8n_workflow_example.json` contient un workflow complet à importer dans n8n.

## 📊 États des jobs

- **pending** : Job créé, en attente
- **processing** : Génération en cours
- **completed** : Vidéo prête
- **failed** : Erreur lors de la génération

## 🧪 Tests avec curl

### Créer une vidéo
```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Les dauphins sont incroyables !",
    "voice": "fr-FR-HenriNeural",
    "num_images": 5
  }'
```

### Vérifier le statut
```bash
JOB_ID="votre-job-id-ici"
curl http://localhost:8000/status/$JOB_ID
```

### Télécharger la vidéo
```bash
curl http://localhost:8000/video/$JOB_ID -o ma_video.mp4
```

## 🔐 Production (optionnel)

Pour déployer en production, ajouter :

1. **Authentification** (API Key)
2. **Base de données** (PostgreSQL/Redis pour les jobs)
3. **Queue système** (Celery/RQ pour jobs longs)
4. **Stockage cloud** (AWS S3 pour les vidéos)
5. **Rate limiting**
6. **HTTPS/SSL**

### Exemple avec Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t video-api .
docker run -p 8000:8000 video-api
```

## 📞 Support

Pour toute question, vérifier :
- Documentation Swagger : http://localhost:8000/docs
- Logs de l'API dans la console

## 🎯 Exemples d'usage n8n

### Scénario 1 : Génération automatique depuis Google Sheets
1. Google Sheets Trigger → Nouvelle ligne
2. HTTP Request → POST `/generate` avec le texte de la colonne A
3. Wait → 30 secondes
4. Loop → Vérifier statut jusqu'à completion
5. HTTP Request → GET `/video/{job_id}`
6. Google Drive → Upload de la vidéo

### Scénario 2 : Webhook → Vidéo
1. Webhook → Recevoir du texte
2. HTTP Request → POST `/generate`
3. Wait → 20 secondes
4. HTTP Request → GET `/status/{job_id}`
5. IF → Si completed, télécharger sinon re-vérifier
6. Slack/Email → Notifier avec lien vidéo

### Scénario 3 : Batch processing
1. Schedule Trigger → Tous les jours à 8h
2. Google Sheets → Lire tous les textes à traiter
3. Loop → Pour chaque ligne
4. HTTP Request → POST `/generate`
5. Attendre tous les jobs
6. Compiler et envoyer rapport

## 🚨 Résolution de problèmes

### L'API ne démarre pas
```bash
# Vérifier que le port 8000 est libre
lsof -i :8000

# Installer les dépendances manquantes
pip install -r requirements.txt
```

### Les vidéos ne sont pas générées
- Vérifier les logs dans la console
- S'assurer que ffmpeg et imagemagick sont installés
- Vérifier les permissions d'écriture dans `/output`

### n8n ne peut pas se connecter
- Vérifier que l'API tourne : `curl http://localhost:8000`
- Si n8n est dans Docker, utiliser `host.docker.internal` au lieu de `localhost`
