# backend-video-creation

Transforme un texte en vidéo verticale 1080x1920 pour TikTok ou YouTube Shorts : une voix de synthèse lit le texte, les sous-titres s'affichent mot par mot, et des images ou des clips courts trouvés à partir des mots-clés défilent derrière, avec une musique de fond.

## Fonctionnement

1. edge-tts génère la voix. Le débit, la hauteur et les pauses se règlent par requête.
2. Whisper transcrit cet audio pour récupérer le minutage de chaque mot, ce qui sert aux sous-titres.
3. Les mots-clés du texte, adaptés au thème visuel choisi (stoicism, nature, luxury, minimalist, motivation, dark ou business), servent à chercher des photos et des vidéos sur Pexels. Picsum sert de secours.
4. MoviePy assemble les images, la voix, les sous-titres et la musique.

## Lancer

Il faut ffmpeg, ImageMagick et une clé API Pexels.

```bash
pip install -r requirements.txt
cp .env.example .env    # mettre PEXELS_API_KEY
```

En script, à partir du texte de `input.txt` :

```bash
python main.py          # la vidéo sort dans output/
```

En API (FastAPI, port 6000, documentation sur `/docs`) :

```bash
python api.py
curl -X POST localhost:6000/generate -H "Content-Type: application/json" \
  -d '{"text": "Silence is the most powerful force in the universe.", "language": "en"}'
```

`POST /generate` renvoie un `job_id`. On suit la génération avec `GET /status/{job_id}` et on récupère le fichier avec `GET /video/{job_id}`.

La vidéo peut aussi être envoyée automatiquement sur un émulateur Android : voir [docs/ANDROID_SETUP.md](docs/ANDROID_SETUP.md). Les voix disponibles sont listées dans [docs/VOIX_TTS_GUIDE.md](docs/VOIX_TTS_GUIDE.md).

## Licence

MIT. Les musiques de fond viennent d'Incompetech (Kevin MacLeod, CC BY 4.0).
