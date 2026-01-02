#!/usr/bin/env python3
"""
API Backend pour n8n - Génération de vidéos virales
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from pathlib import Path
import uuid
import json
from datetime import datetime
from typing import Optional, Literal, List
import asyncio

# Importer les fonctions du script principal
from main import (
    generate_audio, extract_keywords, download_images,
    transcribe_audio, ensure_directories,
    AUDIO_DIR, OUTPUT_DIR
)

app = FastAPI(title="API Génération Vidéo Virale", version="1.0.0")

# Stockage des jobs en mémoire (pour production, utiliser Redis)
jobs_db = {}


class SubtitleConfig(BaseModel):
    """Configuration des sous-titres."""
    font: Optional[str] = Field(
        default="/System/Library/Fonts/Helvetica.ttc",
        description="Chemin vers le fichier de police ou nom de la police"
    )
    font_size: Optional[int] = Field(default=90, ge=20, le=200, description="Taille de la police")
    color: Optional[str] = Field(default="yellow", description="Couleur du texte (nom ou #HEX)")
    stroke_color: Optional[str] = Field(default="black", description="Couleur de la bordure")
    stroke_width: Optional[int] = Field(default=3, ge=0, le=10, description="Épaisseur de la bordure")
    position: Optional[Literal["top", "center", "bottom"]] = Field(
        default="center",
        description="Position verticale des sous-titres"
    )
    position_y: Optional[int] = Field(
        default=None,
        description="Position Y personnalisée (override position automatique)"
    )
    bg_color: Optional[str] = Field(default=None, description="Couleur de fond (optionnel)")
    bg_opacity: Optional[float] = Field(default=0.7, ge=0.0, le=1.0, description="Opacité du fond")
    word_by_word: Optional[bool] = Field(default=True, description="Afficher mot par mot ou phrase complète")
    max_words_per_line: Optional[int] = Field(default=1, ge=1, le=10, description="Nombre max de mots par ligne")


class VideoConfig(BaseModel):
    """Configuration de la vidéo."""
    width: Optional[int] = Field(default=1080, ge=720, le=4096, description="Largeur de la vidéo")
    height: Optional[int] = Field(default=1920, ge=720, le=4096, description="Hauteur de la vidéo")
    fps: Optional[int] = Field(default=30, ge=15, le=60, description="Images par seconde")
    num_images: Optional[int] = Field(default=5, ge=1, le=20, description="Nombre d'images")
    apply_ken_burns: Optional[bool] = Field(default=True, description="Appliquer l'effet Ken Burns (zoom)")
    enable_loop: Optional[bool] = Field(
        default=True,
        description="Créer une boucle parfaite entre la fin et le début de la vidéo"
    )
    loop_transition_duration: Optional[float] = Field(
        default=1.5,
        ge=0.5,
        le=5.0,
        description="Durée de la transition de boucle en secondes"
    )
    background_music_volume: Optional[float] = Field(
        default=0.1,
        ge=0.0,
        le=1.0,
        description="Volume de la musique de fond (0.0 à 1.0)"
    )
    background_music_url: Optional[str] = Field(
        default=None,
        description="URL de la musique de fond à télécharger (MP3)"
    )
    use_default_music: Optional[bool] = Field(
        default=False,
        description="Utiliser une musique libre de droits aléatoire"
    )
    visual_theme: Optional[str] = Field(
        default="stoicism",
        description="Thème visuel pour les images/vidéos: stoicism, nature, luxury, minimalist, motivation, dark, business"
    )
    use_videos: Optional[bool] = Field(
        default=False,
        description="Utiliser des vidéos courtes au lieu d'images statiques (plus viral pour TikTok/Shorts)"
    )


class VideoRequest(BaseModel):
    """Requête pour créer une vidéo."""
    text: str = Field(..., min_length=10, description="Texte pour la narration")
    voice: Optional[str] = Field(
        default="en-US-ChristopherNeural",
        description="Voix à utiliser (edge-tts voice name). Ex: en-US-ChristopherNeural (EN), fr-FR-HenriNeural (FR), es-ES-AlvaroNeural (ES)"
    )
    language: Optional[str] = Field(
        default="en",
        description="Code de langue pour l'extraction de mots-clés (en, fr, es, de, it, etc.)"
    )
    keywords: Optional[List[str]] = Field(
        default=None,
        description="Mots-clés personnalisés pour les images (si None, extraction automatique du texte). Ex: ['power', 'authority', 'business']"
    )
    subtitle_config: Optional[SubtitleConfig] = Field(
        default=None,
        description="Configuration des sous-titres"
    )
    video_config: Optional[VideoConfig] = Field(
        default=None,
        description="Configuration de la vidéo"
    )


class JobStatus(BaseModel):
    job_id: str
    status: str  # pending, processing, completed, failed
    progress: int  # 0-100
    message: str
    video_url: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None
    error: Optional[str] = None


async def process_video_job(
    job_id: str,
    text: str,
    voice: str,
    language: str,
    custom_keywords: Optional[List[str]],
    subtitle_config: SubtitleConfig,
    video_config: VideoConfig,
    visual_theme: str = "stoicism",
    use_videos: bool = False
):
    """Traite la génération de vidéo en arrière-plan avec thèmes visuels et support vidéos."""
    try:
        # Charger les fonctions avec configuration dynamique
        from main import create_video_with_config
        
        # Mise à jour du statut
        jobs_db[job_id]["status"] = "processing"
        jobs_db[job_id]["progress"] = 10
        jobs_db[job_id]["message"] = "Préparation des dossiers..."
        
        ensure_directories()
        
        # Écrire le texte dans un fichier temporaire
        temp_input = Path(f"temp_input_{job_id}.txt")
        temp_input.write_text(text, encoding='utf-8')
        
        # Génération audio avec voix spécifiée
        jobs_db[job_id]["progress"] = 20
        jobs_db[job_id]["message"] = "Génération de l'audio..."
        audio_path = await generate_audio(text, voice)
        
        # Extraction mots-clés et téléchargement images/vidéos
        jobs_db[job_id]["progress"] = 40
        
        if use_videos:
            jobs_db[job_id]["message"] = f"Téléchargement des vidéos (thème: {visual_theme})..."
        else:
            jobs_db[job_id]["message"] = f"Téléchargement des images (thème: {visual_theme})..."
        
        # Utiliser keywords personnalisés ou extraction automatique
        if custom_keywords and len(custom_keywords) > 0:
            keywords = custom_keywords[:video_config.num_images]
            print(f"  ✓ Keywords personnalisés : {keywords}")
        else:
            keywords = extract_keywords(text, video_config.num_images, language)
        
        # Télécharger vidéos ou images selon configuration
        if use_videos:
            from main import download_videos
            media_paths = download_videos(keywords, visual_theme)
        else:
            media_paths = download_images(keywords, visual_theme)
        
        # Transcription audio
        jobs_db[job_id]["progress"] = 60
        jobs_db[job_id]["message"] = "Transcription de l'audio..."
        transcription = transcribe_audio(audio_path)
        
        # Création de la vidéo avec configuration personnalisée
        jobs_db[job_id]["progress"] = 80
        jobs_db[job_id]["message"] = "Création de la vidéo..."
        
        # Renommer la vidéo avec l'ID du job
        output_video = OUTPUT_DIR / f"video_{job_id}.mp4"
        video_path = create_video_with_config(
            media_paths,  # Peut être images ou vidéos
            audio_path,
            transcription,
            subtitle_config,
            video_config,
            str(output_video)
        )
        
        # Nettoyage
        if temp_input.exists():
            temp_input.unlink()
        
        # Succès
        jobs_db[job_id]["status"] = "completed"
        jobs_db[job_id]["progress"] = 100
        jobs_db[job_id]["message"] = "Vidéo générée avec succès !"
        jobs_db[job_id]["video_url"] = f"/video/{job_id}"
        jobs_db[job_id]["completed_at"] = datetime.now().isoformat()
        
    except Exception as e:
        # Erreur
        jobs_db[job_id]["status"] = "failed"
        jobs_db[job_id]["message"] = "Erreur lors de la génération"
        jobs_db[job_id]["error"] = str(e)
        jobs_db[job_id]["completed_at"] = datetime.now().isoformat()


@app.get("/")
def root():
    """Page d'accueil de l'API."""
    return {
        "name": "API Génération Vidéo Virale",
        "version": "1.0.0",
        "endpoints": {
            "POST /generate": "Créer une nouvelle vidéo",
            "GET /status/{job_id}": "Vérifier le statut d'un job",
            "GET /video/{job_id}": "Télécharger la vidéo",
            "GET /jobs": "Liste de tous les jobs"
        }
    }


@app.post("/generate", response_model=JobStatus)
async def generate_video(request: VideoRequest, background_tasks: BackgroundTasks):
    """
    Crée une nouvelle vidéo virale avec thème visuel personnalisable.
    
    - **text**: Le texte pour la vidéo (narration)
    - **voice**: La voix à utiliser (défaut: en-US-ChristopherNeural)
    - **language**: Langue pour extraction keywords (défaut: en)
    - **keywords**: Mots-clés personnalisés pour images (optionnel)
    - **subtitle_config**: Configuration des sous-titres (optionnel)
    - **video_config**: Configuration vidéo incluant visual_theme et use_videos (optionnel)
    
    Thèmes visuels disponibles:
    - stoicism: Visuels sombres, lions, statues, océan dramatique
    - nature: Paysages naturels apaisants
    - luxury: Lifestyle de luxe, richesse
    - minimalist: Design épuré moderne
    - motivation: Inspiration, achievement
    - dark: Ambiance mystérieuse
    - business: Monde professionnel
    
    Retourne un job_id pour suivre la progression.
    """
    # Créer un job unique
    job_id = str(uuid.uuid4())
    
    # Utiliser les valeurs par défaut si non fournies
    subtitle_config = request.subtitle_config or SubtitleConfig()
    video_config = request.video_config or VideoConfig()
    
    # Extraire visual_theme et use_videos
    visual_theme = video_config.visual_theme or "stoicism"
    use_videos = video_config.use_videos or False
    
    # Initialiser le job
    jobs_db[job_id] = {
        "job_id": job_id,
        "status": "pending",
        "progress": 0,
        "message": "Job créé, en attente de traitement...",
        "video_url": None,
        "created_at": datetime.now().isoformat(),
        "completed_at": None,
        "error": None,
        "text": request.text,
        "voice": request.voice,
        "language": request.language,
        "visual_theme": visual_theme,
        "use_videos": use_videos,
        "subtitle_config": subtitle_config.model_dump(),
        "video_config": video_config.model_dump()
    }
    
    # Lancer le traitement en arrière-plan
    background_tasks.add_task(
        process_video_job,
        job_id,
        request.text,
        request.voice,
        request.language,
        request.keywords,
        subtitle_config,
        video_config,
        visual_theme,
        use_videos
    )
    
    return JobStatus(**jobs_db[job_id])


@app.post("/generate-from-file")
async def generate_from_file(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Crée une vidéo à partir d'un fichier texte.
    
    - **file**: Fichier .txt contenant le texte
    """
    # Lire le contenu du fichier
    content = await file.read()
    text = content.decode('utf-8')
    
    # Créer un job
    request = VideoRequest(text=text)
    return await generate_video(request, background_tasks)


@app.post("/upload-music")
async def upload_music(file: UploadFile = File(...)):
    """
    Upload une musique de fond à utiliser dans les vidéos.
    
    - **file**: Fichier audio (MP3, WAV, etc.)
    
    Retourne le nom du fichier uploadé.
    """
    from main import MUSIC_DIR
    import shutil
    
    # Vérifier l'extension
    if not file.filename.lower().endswith(('.mp3', '.wav', '.m4a', '.ogg')):
        raise HTTPException(
            status_code=400,
            detail="Format non supporté. Utilisez MP3, WAV, M4A ou OGG"
        )
    
    # Sauvegarder le fichier
    music_path = MUSIC_DIR / file.filename
    
    with open(music_path, 'wb') as f:
        shutil.copyfileobj(file.file, f)
    
    return {
        "message": "Musique uploadée avec succès",
        "filename": file.filename,
        "path": str(music_path)
    }


@app.get("/music-list")
def list_music_files():
    """
    Liste toutes les musiques disponibles.
    """
    from main import MUSIC_DIR
    
    music_files = []
    if MUSIC_DIR.exists():
        for file in MUSIC_DIR.glob("*"):
            if file.suffix.lower() in ['.mp3', '.wav', '.m4a', '.ogg']:
                music_files.append({
                    "filename": file.name,
                    "size": file.stat().st_size,
                    "path": str(file)
                })
    
    return {
        "total": len(music_files),
        "files": music_files
    }


@app.delete("/music/{filename}")
def delete_music_file(filename: str):
    """
    Supprime un fichier de musique.
    """
    from main import MUSIC_DIR
    
    music_path = MUSIC_DIR / filename
    
    if not music_path.exists():
        raise HTTPException(status_code=404, detail="Fichier introuvable")
    
    music_path.unlink()
    
    return {"message": "Musique supprimée avec succès"}


@app.get("/status/{job_id}", response_model=JobStatus)
def get_job_status(job_id: str):
    """
    Récupère le statut d'un job.
    
    - **job_id**: L'ID du job à vérifier
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job non trouvé")
    
    return JobStatus(**jobs_db[job_id])


@app.get("/video/{job_id}")
def download_video(job_id: str):
    """
    Télécharge la vidéo générée.
    
    - **job_id**: L'ID du job
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job non trouvé")
    
    job = jobs_db[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"La vidéo n'est pas prête. Statut: {job['status']}"
        )
    
    video_path = OUTPUT_DIR / f"video_{job_id}.mp4"
    
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Fichier vidéo introuvable")
    
    return FileResponse(
        path=str(video_path),
        media_type="video/mp4",
        filename=f"video_{job_id}.mp4"
    )


@app.get("/jobs")
def list_jobs():
    """Liste tous les jobs."""
    return {
        "total": len(jobs_db),
        "jobs": [JobStatus(**job) for job in jobs_db.values()]
    }


@app.delete("/job/{job_id}")
def delete_job(job_id: str):
    """
    Supprime un job et sa vidéo associée.
    
    - **job_id**: L'ID du job à supprimer
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job non trouvé")
    
    # Supprimer la vidéo si elle existe
    video_path = OUTPUT_DIR / f"video_{job_id}.mp4"
    if video_path.exists():
        video_path.unlink()
    
    # Supprimer le job
    del jobs_db[job_id]
    
    return {"message": "Job supprimé avec succès"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
