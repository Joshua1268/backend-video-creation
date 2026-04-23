#!/usr/bin/env python3
"""
API REST pour génération de vidéos virales - Architecture modulaire
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from pathlib import Path
import uuid
from datetime import datetime
from typing import Optional, Literal, List
import asyncio
import sys

# Configuration
from config import (
    ensure_directories, AUDIO_DIR, OUTPUT_DIR,
    ANDROID_AUTO_TRANSFER, ANDROID_EMULATOR_NAME,
    ANDROID_DESTINATION, ANDROID_AUTO_START_EMULATOR
)

# Modules
from modules.audio import generate_audio, transcribe_audio
from modules.keywords import extract_keywords
from modules.themes import VISUAL_THEMES
from modules.media_download import download_images, download_videos
from modules.video_creation import create_video_with_config
from modules.android_transfer import transfer_to_android

app = FastAPI(title="API Génération Vidéo Virale", version="2.0.0")

jobs_db = {}


# === MODELS ===

class TTSConfig(BaseModel):
    """Configuration de la voix TTS (Text-to-Speech)."""
    speed: Optional[float] = Field(default=0.94, ge=0.5, le=2.0, description="Vitesse de la voix (0.5=lent, 1.0=normal, 2.0=rapide)")
    pitch: Optional[str] = Field(default="-3%", description="Hauteur de la voix (-50% à +50%, ex: '-3%', '+10%')")
    style: Optional[str] = Field(default="neutral", description="Style de narration: neutral, narration, calm, cheerful, excited, etc.")
    pause_after_sentence: Optional[int] = Field(default=400, ge=0, le=2000, description="Pause en ms après les phrases clés (300-500ms recommandé)")


class SubtitleConfig(BaseModel):
    """Configuration des sous-titres."""
    font: Optional[str] = Field(default="/System/Library/Fonts/Supplemental/Arial Black.ttf")
    font_size: Optional[int] = Field(default=90, ge=20, le=200)
    color: Optional[str] = Field(default="yellow")
    stroke_color: Optional[str] = Field(default="black")
    stroke_width: Optional[int] = Field(default=3, ge=0, le=10)
    position: Optional[Literal["top", "center", "bottom"]] = Field(default="center")
    position_y: Optional[int] = None
    bg_color: Optional[str] = None
    bg_opacity: Optional[float] = Field(default=0.7, ge=0.0, le=1.0)
    word_by_word: Optional[bool] = Field(default=True)
    max_words_per_line: Optional[int] = Field(default=1, ge=1, le=10)


class VideoConfig(BaseModel):
    """Configuration de la vidéo."""
    width: Optional[int] = Field(default=1080, ge=720, le=4096)
    height: Optional[int] = Field(default=1920, ge=720, le=4096)
    fps: Optional[int] = Field(default=30, ge=15, le=60)
    num_images: Optional[int] = Field(default=5, ge=1, le=50)
    apply_ken_burns: Optional[bool] = Field(default=True)
    ken_burns_zoom_speed: Optional[float] = Field(default=0.1, ge=0.01, le=0.5, description="Vitesse du zoom Ken Burns (0.01=très lent, 0.5=très rapide)")
    enable_loop: Optional[bool] = Field(default=False, description="Créer une boucle parfaite (LENT, désactivé par défaut - TikTok/YouTube boucle automatiquement)")
    loop_transition_duration: Optional[float] = Field(default=1.5, ge=0.1, le=5.0, description="Durée de la transition de loop en secondes (0.1=très rapide, 1.5=normal, 5.0=lent)")
    background_music_volume: Optional[float] = Field(default=0.1, ge=0.0, le=1.0)
    background_music_url: Optional[str] = None
    use_default_music: Optional[bool] = Field(default=False)
    visual_theme: Optional[str] = Field(default="stoicism")
    use_videos: Optional[bool] = Field(default=False)
    custom_image_keywords: Optional[List[str]] = Field(default=None, description="Mots-clés Pexels exacts pour les images (ex: 'wolf eyes', 'dark forest'). Si fourni, ignore la logique automatique.")
    custom_video_keywords: Optional[List[str]] = Field(default=None, description="Mots-clés Pexels exacts pour les vidéos portrait (ex: 'man walking fog', 'rain city night'). Si fourni, ignore la logique automatique.")
    cover_text: Optional[str] = Field(default=None, description="Texte affiché 0.1s sur la première image/vidéo pour la couverture TikTok (ex: 'NEVER LOOK AWAY'). Invisible pendant la lecture.")
    # Android Transfer
    android_transfer: Optional[bool] = Field(default=None, description="Transférer vers Android (None=utiliser config .env, True=forcer, False=désactiver)")
    android_emulator: Optional[str] = Field(default=None, description="Nom de l'émulateur cible (None=utiliser config .env)")
    android_destination: Optional[str] = Field(default=None, description="Dossier sur Android (None=utiliser config .env)")


class VideoRequest(BaseModel):
    """Requête pour créer une vidéo."""
    text: str = Field(..., min_length=10)
    voice: Optional[str] = Field(default="en-US-ChristopherNeural")
    language: Optional[str] = Field(default="en")
    keywords: Optional[List[str]] = None
    tts_config: Optional[TTSConfig] = None
    subtitle_config: Optional[SubtitleConfig] = None
    video_config: Optional[VideoConfig] = None


class JobStatus(BaseModel):
    job_id: str
    status: str
    progress: int
    message: str
    video_url: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None
    error: Optional[str] = None


# === BACKGROUND TASKS ===

async def process_video_job(
    job_id: str,
    text: str,
    voice: str,
    language: str,
    custom_keywords: Optional[List[str]],
    tts_config: TTSConfig,
    subtitle_config: SubtitleConfig,
    video_config: VideoConfig,
    visual_theme: str,
    use_videos: bool
):
    """Traite la génération de vidéo en arrière-plan."""
    try:
        ensure_directories()
        
        jobs_db[job_id]["status"] = "processing"
        jobs_db[job_id]["progress"] = 20
        jobs_db[job_id]["message"] = "Génération audio..."
        
        audio_path = await generate_audio(
            text, 
            voice,
            speed=tts_config.speed,
            pitch=tts_config.pitch,
            style=tts_config.style,
            pause_after_sentence=tts_config.pause_after_sentence
        )
        
        jobs_db[job_id]["progress"] = 40
        jobs_db[job_id]["message"] = f"Téléchargement médias (thème: {visual_theme})..."
        
        if custom_keywords:
            keywords = custom_keywords[:video_config.num_images]
        else:
            keywords = extract_keywords(text, video_config.num_images, language)
        
        print(f"\n🔍 DEBUG: Keywords = {keywords}")
        print(f"🔍 DEBUG: custom_image_keywords = {video_config.custom_image_keywords}")
        print(f"🔍 DEBUG: custom_video_keywords = {video_config.custom_video_keywords}")
        print(f"🔍 DEBUG: Lancement ThreadPoolExecutor...")
        
        # Exécuter les téléchargements dans un thread pool (évite de bloquer l'async)
        import concurrent.futures
        try:
            with concurrent.futures.ThreadPoolExecutor() as executor:
                if use_videos:
                    print("🔍 DEBUG: Mode vidéos - appel download_videos()...")
                    media_paths = await asyncio.get_event_loop().run_in_executor(
                        executor,
                        lambda: download_videos(
                            keywords, 
                            visual_theme,
                            custom_video_keywords=video_config.custom_video_keywords
                        )
                    )
                else:
                    print("🔍 DEBUG: Mode images - appel download_images()...")
                    media_paths = await asyncio.get_event_loop().run_in_executor(
                        executor,
                        lambda: download_images(
                            keywords, 
                            visual_theme,
                            custom_image_keywords=video_config.custom_image_keywords
                        )
                    )
            print(f"🔍 DEBUG: ThreadPoolExecutor terminé, {len(media_paths)} médias")
        except Exception as e:
            print(f"\n❌ ERREUR dans ThreadPoolExecutor: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
        
        jobs_db[job_id]["progress"] = 60
        jobs_db[job_id]["message"] = "Transcription..."
        
        transcription = transcribe_audio(audio_path)
        
        jobs_db[job_id]["progress"] = 80
        jobs_db[job_id]["message"] = "Montage vidéo..."
        
        output_video = OUTPUT_DIR / f"video_{job_id}.mp4"
        video_path = create_video_with_config(
            media_paths,
            audio_path,
            transcription,
            subtitle_config,
            video_config,
            str(output_video)
        )
        
        jobs_db[job_id]["status"] = "completed"
        jobs_db[job_id]["progress"] = 100
        jobs_db[job_id]["message"] = "Vidéo créée!"
        jobs_db[job_id]["video_url"] = f"/video/{job_id}"
        jobs_db[job_id]["completed_at"] = datetime.now().isoformat()
        
        # Transfert Android (si activé)
        android_enabled = video_config.android_transfer if video_config.android_transfer is not None else ANDROID_AUTO_TRANSFER
        
        if android_enabled:
            jobs_db[job_id]["progress"] = 95
            jobs_db[job_id]["message"] = "Transfert vers Android..."
            
            emulator_name = video_config.android_emulator or ANDROID_EMULATOR_NAME
            destination = video_config.android_destination or ANDROID_DESTINATION
            
            try:
                success = transfer_to_android(
                    video_path=str(output_video),
                    destination=destination,
                    auto_start_emulator=ANDROID_AUTO_START_EMULATOR,
                    emulator_name=emulator_name
                )
                
                if success:
                    jobs_db[job_id]["message"] = "Vidéo créée et transférée vers Android!"
                    print(f"✅ Vidéo {job_id} transférée vers Android")
                else:
                    jobs_db[job_id]["message"] = "Vidéo créée (transfert Android échoué)"
                    print(f"⚠️ Échec transfert Android pour {job_id}")
            except Exception as e:
                print(f"⚠️ Erreur transfert Android: {e}")
                jobs_db[job_id]["message"] = "Vidéo créée (erreur transfert Android)"
            
            jobs_db[job_id]["progress"] = 100
        
    except Exception as e:
        jobs_db[job_id]["status"] = "failed"
        jobs_db[job_id]["error"] = str(e)
        jobs_db[job_id]["message"] = f"Erreur: {str(e)}"


# === ENDPOINTS ===

@app.get("/")
async def root():
    """Informations sur l'API."""
    return {
        "name": "API Génération Vidéo Virale",
        "version": "2.0.0",
        "features": [
            "Thèmes visuels",
            "Vidéos courtes",
            "Loop parfait",
            "Transfert Android automatique"
        ],
        "themes": list(VISUAL_THEMES.keys()),
        "android": {
            "enabled": ANDROID_AUTO_TRANSFER,
            "emulator": ANDROID_EMULATOR_NAME,
            "destination": ANDROID_DESTINATION
        },
        "endpoints": {
            "POST /generate": "Créer une vidéo",
            "GET /status/{job_id}": "Statut du job",
            "GET /video/{job_id}": "Télécharger la vidéo",
            "GET /jobs": "Lister tous les jobs",
            "DELETE /job/{job_id}": "Supprimer un job"
        }
    }


@app.post("/generate", response_model=JobStatus)
async def generate_video(request: VideoRequest, background_tasks: BackgroundTasks):
    """
    Crée une nouvelle vidéo virale avec thème visuel.
    
    Thèmes: stoicism, nature, luxury, minimalist, motivation, dark, business
    """
    job_id = str(uuid.uuid4())
    
    tts_config = request.tts_config or TTSConfig()
    subtitle_config = request.subtitle_config or SubtitleConfig()
    video_config = request.video_config or VideoConfig()
    
    visual_theme = video_config.visual_theme or "stoicism"
    use_videos = video_config.use_videos or False
    
    jobs_db[job_id] = {
        "job_id": job_id,
        "status": "pending",
        "progress": 0,
        "message": "Job créé...",
        "video_url": None,
        "created_at": datetime.now().isoformat(),
        "completed_at": None,
        "error": None
    }
    
    background_tasks.add_task(
        process_video_job,
        job_id, request.text, request.voice, request.language,
        request.keywords, tts_config, subtitle_config, video_config,
        visual_theme, use_videos
    )
    
    return JobStatus(**jobs_db[job_id])


@app.get("/status/{job_id}", response_model=JobStatus)
async def get_status(job_id: str):
    """Récupère le statut d'un job."""
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job introuvable")
    return JobStatus(**jobs_db[job_id])


@app.get("/video/{job_id}")
async def get_video(job_id: str):
    """Télécharge la vidéo générée."""
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job introuvable")
    
    if jobs_db[job_id]["status"] != "completed":
        raise HTTPException(status_code=400, detail="Vidéo pas encore prête")
    
    video_path = OUTPUT_DIR / f"video_{job_id}.mp4"
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Fichier vidéo introuvable")
    
    return FileResponse(
        video_path,
        media_type="video/mp4",
        filename=f"video_{job_id}.mp4"
    )


@app.get("/jobs")
async def list_jobs():
    """Liste tous les jobs."""
    return {"jobs": list(jobs_db.values())}


@app.delete("/job/{job_id}")
async def delete_job(job_id: str):
    """Supprime un job et sa vidéo."""
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job introuvable")
    
    video_path = OUTPUT_DIR / f"video_{job_id}.mp4"
    if video_path.exists():
        video_path.unlink()
    
    del jobs_db[job_id]
    return {"message": "Job supprimé"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=6000)
