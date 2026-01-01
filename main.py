#!/usr/bin/env python3
"""
Script de production vidéo virale 9:16 pour YouTube Shorts et TikTok
"""
import os
import asyncio
import re
from pathlib import Path
import requests
from moviepy import (
    VideoFileClip, AudioFileClip, ImageClip, CompositeVideoClip,
    CompositeAudioClip, TextClip, concatenate_videoclips
)
import moviepy.config as moviepy_config
import edge_tts
import whisper

# Configuration ImageMagick pour macOS
# Dans MoviePy 2.x, on configure directement la variable
if os.path.exists("/opt/homebrew/bin/magick"):
    os.environ["IMAGEMAGICK_BINARY"] = "/opt/homebrew/bin/magick"

# Constantes
WIDTH = 1080
HEIGHT = 1920
FPS = 30
INPUT_FILE = "input.txt"
OUTPUT_DIR = Path("output")
ASSETS_DIR = Path("assets")
AUDIO_DIR = ASSETS_DIR / "audio"
IMAGES_DIR = ASSETS_DIR / "images"
MUSIC_DIR = Path("music")
FONTS_DIR = Path("fonts")

# Configuration
VOICE = "fr-FR-HenriNeural"
BACKGROUND_MUSIC_VOLUME = 0.1
TRANSITION_DURATION = 0.5
SUBTITLE_FONT = "/System/Library/Fonts/Helvetica.ttc"  # Chemin complet vers police système
SUBTITLE_SIZE = 90
SUBTITLE_COLOR = "yellow"
SUBTITLE_STROKE_COLOR = "black"
SUBTITLE_STROKE_WIDTH = 3


def ensure_directories():
    """Crée les dossiers nécessaires s'ils n'existent pas."""
    for directory in [OUTPUT_DIR, AUDIO_DIR, IMAGES_DIR, MUSIC_DIR]:
        directory.mkdir(parents=True, exist_ok=True)
    print("✓ Dossiers créés/vérifiés")


def read_input_text():
    """Lit le texte depuis input.txt."""
    if not Path(INPUT_FILE).exists():
        raise FileNotFoundError(f"Le fichier {INPUT_FILE} n'existe pas.")
    
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        text = f.read().strip()
    
    print(f"✓ Texte lu : {len(text)} caractères")
    return text


async def generate_audio(text):
    """Génère l'audio avec edge_tts."""
    output_path = AUDIO_DIR / "voice.mp3"
    
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(str(output_path))
    
    print(f"✓ Audio généré : {output_path}")
    return output_path


def extract_keywords(text, num_keywords=5):
    """Extrait des mots-clés simples du texte."""
    # Nettoyer le texte
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    
    # Mots à exclure
    stop_words = {
        'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du', 'et', 'ou', 'mais',
        'pour', 'dans', 'sur', 'avec', 'sans', 'par', 'ce', 'qui', 'que', 'quoi',
        'dont', 'où', 'est', 'sont', 'a', 'ai', 'as', 'ont', 'été', 'être',
        'avoir', 'fait', 'faire', 'plus', 'moins', 'très', 'trop', 'bien', 'mal'
    }
    
    # Compter les mots
    words = text.split()
    word_freq = {}
    for word in words:
        if len(word) > 3 and word not in stop_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Trier par fréquence et prendre les plus fréquents
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    keywords = [word for word, _ in sorted_words[:num_keywords]]
    
    # Si pas assez de mots-clés, générer des mots-clés génériques
    if len(keywords) < num_keywords:
        generic = ['nature', 'voyage', 'aventure', 'beauté', 'découverte']
        keywords.extend(generic[:num_keywords - len(keywords)])
    
    print(f"✓ Mots-clés extraits : {keywords}")
    return keywords


def create_fallback_image(output_path, keyword):
    """Crée une image de secours avec un fond de couleur et le mot-clé."""
    from PIL import Image, ImageDraw, ImageFont
    import random
    
    # Créer une image avec fond coloré
    colors = [
        (52, 152, 219),   # Bleu
        (46, 204, 113),   # Vert
        (155, 89, 182),   # Violet
        (241, 196, 15),   # Jaune
        (230, 126, 34),   # Orange
        (231, 76, 60),    # Rouge
    ]
    
    color = random.choice(colors)
    img = Image.new('RGB', (1080, 1920), color)
    draw = ImageDraw.Draw(img)
    
    # Ajouter le texte
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 100)
    except:
        font = ImageFont.load_default()
    
    # Centrer le texte
    text = keyword.upper()
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (1080 - text_width) // 2
    y = (1920 - text_height) // 2
    
    draw.text((x, y), text, fill=(255, 255, 255), font=font)
    
    # Sauvegarder
    img.save(output_path)


def download_images(keywords):
    """Télécharge des images HD gratuites depuis plusieurs sources."""
    import time
    image_paths = []
    
    for i, keyword in enumerate(keywords):
        output_path = IMAGES_DIR / f"image_{i+1}.jpg"
        print(f"  Téléchargement image {i+1}/5 : {keyword}...")
        
        # Essayer d'abord Pixabay (meilleure qualité + recherche par mot-clé)
        success = download_from_pixabay(keyword, output_path)
        
        # Si échec, essayer Picsum (photos aléatoires haute qualité)
        if not success:
            print(f"    → Tentative avec Picsum...")
            success = download_from_picsum(output_path)
        
        # Dernier recours : image générée localement
        if not success:
            print(f"    → Génération d'une image locale...")
            create_fallback_image(output_path, keyword)
        
        image_paths.append(output_path)
    
    print(f"✓ {len(image_paths)} images préparées")
    return image_paths


def download_from_pixabay(keyword, output_path):
    """Télécharge une image depuis Pixabay (gratuit, photos de qualité)."""
    try:
        # Utiliser l'API Pixabay sans clé (via leur CDN public)
        # Note: pour production, obtenir une clé gratuite sur pixabay.com/api
        import random
        
        # Traduire le mot-clé en anglais pour de meilleurs résultats
        translations = {
            'leur': 'nature', 'dauphins': 'dolphins', 'dorment': 'sleep',
            'cerveau': 'brain', 'pendant': 'during', 'fascinantes': 'fascinating',
            'créatures': 'creatures', 'maintenir': 'maintain', 'éveillée': 'awake'
        }
        translated_keyword = translations.get(keyword.lower(), keyword)
        
        # Rechercher via l'API Pixabay (nécessite une clé gratuite)
        # Alternative: utiliser leurs images populaires
        encoded_keyword = requests.utils.quote(translated_keyword)
        
        # Essayer via Lorem Flickr (meilleure alternative)
        url = f"https://loremflickr.com/1080/1920/{encoded_keyword}"
        
        response = requests.get(url, timeout=30, allow_redirects=True)
        if response.status_code == 200 and len(response.content) > 10000:
            with open(output_path, 'wb') as f:
                f.write(response.content)
            print(f"    ✓ Téléchargée pour '{keyword}'")
            return True
        return False
    except Exception as e:
        print(f"    ✗ Échec: {str(e)[:50]}")
        return False


def download_from_picsum(output_path):
    """Télécharge une photo aléatoire de haute qualité depuis Picsum."""
    try:
        import random
        # Picsum Photos - photos aléatoires de haute qualité
        seed = random.randint(1, 100000)
        url = f"https://picsum.photos/seed/{seed}/1080/1920.jpg"
        
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            f.write(response.content)
        
        print(f"    ✓ Téléchargée depuis Picsum")
        return True
    except Exception as e:
        print(f"    ✗ Picsum échoué: {str(e)[:50]}")
        return False


def download_background_music(url, output_path):
    """Télécharge une musique de fond depuis une URL."""
    try:
        print(f"  Téléchargement de la musique depuis {url[:50]}...")
        response = requests.get(url, timeout=60, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"  ✓ Musique téléchargée et sauvegardée")
        return True
    except Exception as e:
        print(f"  ✗ Échec téléchargement musique: {str(e)[:50]}")
        return False


def get_free_background_music():
    """
    Télécharge une musique libre de droits depuis des sources gratuites.
    Utilise un cache pour éviter de retélécharger.
    Retourne le chemin vers le fichier téléchargé.
    """
    import random
    import hashlib
    
    # Liste de musiques libres de droits (Bensound - Creative Commons)
    free_music_sources = [
        {
            "name": "Creative Minds",
            "url": "https://www.bensound.com/bensound-music/bensound-creativeminds.mp3",
            "cache_name": "bensound_creativeminds.mp3"
        },
        {
            "name": "Ukulele",
            "url": "https://www.bensound.com/bensound-music/bensound-ukulele.mp3",
            "cache_name": "bensound_ukulele.mp3"
        },
        {
            "name": "Sunny",
            "url": "https://www.bensound.com/bensound-music/bensound-sunny.mp3",
            "cache_name": "bensound_sunny.mp3"
        }
    ]
    
    # Choisir une musique aléatoire
    music = random.choice(free_music_sources)
    cached_path = MUSIC_DIR / music['cache_name']
    
    # Vérifier si la musique est déjà en cache
    if cached_path.exists():
        print(f"  ✓ Musique '{music['name']}' trouvée en cache")
        return cached_path
    
    print(f"  📻 Téléchargement de musique libre de droits: {music['name']}")
    
    if download_background_music(music['url'], cached_path):
        return cached_path
    
    return None


def get_music_from_url(url):
    """
    Télécharge une musique depuis une URL et la garde en cache.
    Retourne le chemin vers le fichier téléchargé.
    """
    import hashlib
    
    # Créer un nom de fichier basé sur l'URL pour le cache
    url_hash = hashlib.md5(url.encode()).hexdigest()
    cached_path = MUSIC_DIR / f"cached_{url_hash}.mp3"
    
    # Vérifier si déjà en cache
    if cached_path.exists():
        print(f"  ✓ Musique trouvée en cache")
        return cached_path
    
    print(f"  📥 Téléchargement et mise en cache de la musique...")
    
    if download_background_music(url, cached_path):
        return cached_path
    
    return None


def apply_fade_effect(clip, fade_type='in', duration=0.5):
    """Applique un effet de fondu sur un clip."""
    if fade_type == 'in':
        # Fondu entrant : opacité de 0 à 1
        return clip.with_effects([lambda c: c.with_opacity(lambda t: min(1, t / duration))])
    elif fade_type == 'out':
        # Fondu sortant : opacité de 1 à 0 sur les dernières secondes
        clip_duration = clip.duration
        return clip.with_effects([lambda c: c.with_opacity(lambda t: 1 if t < clip_duration - duration else (clip_duration - t) / duration)])
    return clip


def apply_ken_burns_effect(image_path, duration, direction='zoom_in'):
    """Applique un effet Ken Burns (zoom) sur une image."""
    clip = ImageClip(str(image_path), duration=duration)
    
    # Redimensionner pour que l'image remplisse l'écran
    clip = clip.resized(height=HEIGHT)
    if clip.w < WIDTH:
        clip = clip.resized(width=WIDTH)
    
    # Centrer l'image
    clip = clip.with_position(('center', 'center'))
    
    # Effet de zoom
    if direction == 'zoom_in':
        zoom = lambda t: 1 + 0.1 * (t / duration)
    else:
        zoom = lambda t: 1.1 - 0.1 * (t / duration)
    
    clip = clip.resized(lambda t: zoom(t))
    
    return clip


def transcribe_audio(audio_path):
    """Transcrit l'audio avec Whisper."""
    import ssl
    import urllib.request
    
    # Fix SSL pour macOS
    try:
        _create_unverified_https_context = ssl._create_unverified_context
    except AttributeError:
        pass
    else:
        ssl._create_default_https_context = _create_unverified_https_context
    
    print("  Chargement du modèle Whisper...")
    model = whisper.load_model("base")
    
    print("  Transcription en cours...")
    result = model.transcribe(str(audio_path), language="fr", word_timestamps=True)
    
    print(f"✓ Audio transcrit : {len(result['segments'])} segments")
    return result


def create_subtitle_clips(transcription, video_duration):
    """Crée les clips de sous-titres mot par mot."""
    subtitle_clips = []
    
    for segment in transcription['segments']:
        if 'words' not in segment:
            continue
            
        for word_info in segment['words']:
            word = word_info['word'].strip()
            start = word_info['start']
            end = word_info['end']
            
            if start >= video_duration:
                break
            
            # Créer le clip de texte avec marges pour la bordure
            txt_clip = TextClip(
                text=word,
                font_size=SUBTITLE_SIZE,
                color=SUBTITLE_COLOR,
                font=SUBTITLE_FONT,
                stroke_color=SUBTITLE_STROKE_COLOR,
                stroke_width=SUBTITLE_STROKE_WIDTH,
                method='caption',
                size=(WIDTH - 200, None),  # Plus de marge pour la bordure
                text_align='center'
            )
            
            # Positionner au centre avec marge pour éviter la coupure
            txt_clip = txt_clip.with_position(('center', HEIGHT // 2 - 50))
            txt_clip = txt_clip.with_start(start)
            txt_clip = txt_clip.with_duration(end - start)
            
            subtitle_clips.append(txt_clip)
    
    print(f"✓ {len(subtitle_clips)} sous-titres créés")
    return subtitle_clips


def create_subtitle_clips_with_config(transcription, video_duration, config, video_width, video_height):
    """Crée les clips de sous-titres avec configuration personnalisée."""
    subtitle_clips = []
    
    # Calculer la position Y en fonction de la config
    if config.position_y is not None:
        pos_y = config.position_y
    elif config.position == "top":
        pos_y = video_height // 6
    elif config.position == "bottom":
        pos_y = video_height - (video_height // 4)
    else:  # center
        pos_y = video_height // 2 - 50
    
    for segment in transcription['segments']:
        if 'words' not in segment:
            continue
        
        if config.word_by_word:
            # Affichage mot par mot
            for word_info in segment['words']:
                word = word_info['word'].strip()
                start = word_info['start']
                end = word_info['end']
                
                if start >= video_duration:
                    break
                
                # Créer le clip de texte avec marges pour la bordure
                txt_clip = TextClip(
                    text=word,
                    font_size=config.font_size,
                    color=config.color,
                    font=config.font,
                    stroke_color=config.stroke_color,
                    stroke_width=config.stroke_width,
                    method='caption',
                    size=(video_width - 200, None),
                    text_align='center',
                    bg_color=config.bg_color
                )
                
                # Appliquer l'opacité du fond si nécessaire
                if config.bg_color and config.bg_opacity < 1.0:
                    txt_clip = txt_clip.with_opacity(config.bg_opacity)
                
                # Positionner
                txt_clip = txt_clip.with_position(('center', pos_y))
                txt_clip = txt_clip.with_start(start)
                txt_clip = txt_clip.with_duration(end - start)
                
                subtitle_clips.append(txt_clip)
        else:
            # Affichage par phrase/segment
            text = segment['text'].strip()
            start = segment['start']
            end = segment['end']
            
            if start >= video_duration:
                break
            
            txt_clip = TextClip(
                text=text,
                font_size=config.font_size,
                color=config.color,
                font=config.font,
                stroke_color=config.stroke_color,
                stroke_width=config.stroke_width,
                method='caption',
                size=(video_width - 200, None),
                text_align='center',
                bg_color=config.bg_color
            )
            
            if config.bg_color and config.bg_opacity < 1.0:
                txt_clip = txt_clip.with_opacity(config.bg_opacity)
            
            txt_clip = txt_clip.with_position(('center', pos_y))
            txt_clip = txt_clip.with_start(start)
            txt_clip = txt_clip.with_duration(end - start)
            
            subtitle_clips.append(txt_clip)
    
    print(f"✓ {len(subtitle_clips)} sous-titres créés")
    return subtitle_clips


def create_video(image_paths, audio_path, transcription):
    """Crée la vidéo finale avec montage."""
    print("\n🎬 Création de la vidéo...")
    
    # Charger l'audio
    audio = AudioFileClip(str(audio_path))
    total_duration = audio.duration
    
    # Calculer la durée par image
    num_images = len(image_paths)
    duration_per_image = total_duration / num_images
    
    # Créer les clips d'images avec effet Ken Burns
    print("  Application des effets Ken Burns...")
    image_clips = []
    for i, img_path in enumerate(image_paths):
        direction = 'zoom_in' if i % 2 == 0 else 'zoom_out'
        clip = apply_ken_burns_effect(img_path, duration_per_image, direction)
        clip = clip.with_start(i * duration_per_image)
        image_clips.append(clip)
    
    # Créer la vidéo avec les clips séquentiels (sans transitions pour simplifier)
    print("  Assemblage des clips...")
    
    # Composer la vidéo de base avec tous les clips
    video = CompositeVideoClip(image_clips, size=(WIDTH, HEIGHT))
    video = video.with_duration(total_duration)
    
    # Ajouter les sous-titres
    print("  Ajout des sous-titres...")
    subtitle_clips = create_subtitle_clips(transcription, total_duration)
    
    # Composer vidéo finale avec sous-titres
    if subtitle_clips:
        video = CompositeVideoClip([video] + subtitle_clips)
    
    # Ajouter l'audio de la voix
    video = video.with_audio(audio)
    
    # Ajouter la musique de fond si elle existe
    background_music_path = MUSIC_DIR / "background.mp3"
    if background_music_path.exists():
        print("  Ajout de la musique de fond...")
        bg_music = AudioFileClip(str(background_music_path))
        bg_music = bg_music.volumex(BACKGROUND_MUSIC_VOLUME)
        
        # Boucler la musique si nécessaire
        if bg_music.duration < total_duration:
            n_loops = int(total_duration / bg_music.duration) + 1
            bg_music = bg_music.looped(n=n_loops)
        
        bg_music = bg_music.with_duration(total_duration)
        
        # Mixer les audios
        final_audio = CompositeAudioClip([audio, bg_music])
        video = video.with_audio(final_audio)
    
    # Exporter
    output_path = OUTPUT_DIR / "final_video.mp4"
    print(f"\n  Exportation vers {output_path}...")
    
    video.write_videofile(
        str(output_path),
        fps=FPS,
        codec='libx264',
        audio_codec='aac',
        temp_audiofile='temp-audio.m4a',
        remove_temp=True,
        preset='medium',
        threads=4
    )
    
    print(f"\n✅ Vidéo créée avec succès : {output_path}")
    return output_path


def create_video_with_config(image_paths, audio_path, transcription, subtitle_config, video_config, output_path):
    """Crée la vidéo finale avec configuration personnalisée."""
    print("\n🎬 Création de la vidéo...")
    
    # Charger l'audio
    audio = AudioFileClip(str(audio_path))
    total_duration = audio.duration
    
    # Calculer la durée par image
    num_images = len(image_paths)
    duration_per_image = total_duration / num_images
    
    # Créer les clips d'images
    if video_config.apply_ken_burns:
        print("  Application des effets Ken Burns...")
        image_clips = []
        for i, img_path in enumerate(image_paths):
            direction = 'zoom_in' if i % 2 == 0 else 'zoom_out'
            clip = apply_ken_burns_effect_custom(
                img_path, duration_per_image, direction,
                video_config.width, video_config.height
            )
            clip = clip.with_start(i * duration_per_image)
            image_clips.append(clip)
    else:
        print("  Création des clips d'images...")
        image_clips = []
        for i, img_path in enumerate(image_paths):
            clip = ImageClip(str(img_path), duration=duration_per_image)
            clip = clip.resized(height=video_config.height)
            if clip.w < video_config.width:
                clip = clip.resized(width=video_config.width)
            clip = clip.with_position(('center', 'center'))
            clip = clip.with_start(i * duration_per_image)
            image_clips.append(clip)
    
    # Composer la vidéo de base
    print("  Assemblage des clips...")
    video = CompositeVideoClip(image_clips, size=(video_config.width, video_config.height))
    video = video.with_duration(total_duration)
    
    # Ajouter les sous-titres avec configuration
    print("  Ajout des sous-titres...")
    subtitle_clips = create_subtitle_clips_with_config(
        transcription,
        total_duration,
        subtitle_config,
        video_config.width,
        video_config.height
    )
    
    # Composer vidéo finale avec sous-titres
    if subtitle_clips:
        video = CompositeVideoClip([video] + subtitle_clips)
    
    # Ajouter l'audio de la voix
    video = video.with_audio(audio)
    
    # Gestion de la musique de fond avec priorités et cache
    music_path = None
    
    # Priorité 1: URL fournie dans la config (avec cache)
    if hasattr(video_config, 'background_music_url') and video_config.background_music_url:
        music_path = get_music_from_url(video_config.background_music_url)
    
    # Priorité 2: Musique libre de droits automatique (avec cache)
    elif hasattr(video_config, 'use_default_music') and video_config.use_default_music:
        music_path = get_free_background_music()
    
    # Priorité 3: background.mp3 dans le dossier music
    else:
        default_music = MUSIC_DIR / "background.mp3"
        if default_music.exists():
            music_path = default_music
    
    # Ajouter la musique si disponible
    if music_path and Path(music_path).exists():
        print("  Ajout de la musique de fond...")
        bg_music = AudioFileClip(str(music_path))
        bg_music = bg_music.volumex(video_config.background_music_volume)
        
        # Boucler la musique si nécessaire
        if bg_music.duration < total_duration:
            n_loops = int(total_duration / bg_music.duration) + 1
            bg_music = bg_music.looped(n=n_loops)
        
        bg_music = bg_music.with_duration(total_duration)
        
        # Mixer les audios
        final_audio = CompositeAudioClip([audio, bg_music])
        video = video.with_audio(final_audio)
    
    # Exporter
    print(f"\n  Exportation vers {output_path}...")
    
    video.write_videofile(
        str(output_path),
        fps=video_config.fps,
        codec='libx264',
        audio_codec='aac',
        temp_audiofile='temp-audio.m4a',
        remove_temp=True,
        preset='medium',
        threads=4
    )
    
    print(f"\n✅ Vidéo créée avec succès : {output_path}")
    return output_path


def apply_ken_burns_effect_custom(image_path, duration, direction, width, height):
    """Applique un effet Ken Burns avec dimensions personnalisées."""
    clip = ImageClip(str(image_path), duration=duration)
    
    # Redimensionner pour que l'image remplisse l'écran
    clip = clip.resized(height=height)
    if clip.w < width:
        clip = clip.resized(width=width)
    
    # Centrer l'image
    clip = clip.with_position(('center', 'center'))
    
    # Effet de zoom
    if direction == 'zoom_in':
        zoom = lambda t: 1 + 0.1 * (t / duration)
    else:
        zoom = lambda t: 1.1 - 0.1 * (t / duration)
    
    clip = clip.resized(lambda t: zoom(t))
    
    return clip


async def main():
    """Fonction principale."""
    print("🚀 Démarrage de la production vidéo...\n")
    
    try:
        # 1. Préparation
        ensure_directories()
        
        # 2. Lire le texte
        text = read_input_text()
        
        # 3. Générer l'audio
        print("\n🎙️  Génération de l'audio...")
        audio_path = await generate_audio(text)
        
        # 4. Extraire les mots-clés et télécharger les images
        print("\n🖼️  Téléchargement des images...")
        keywords = extract_keywords(text)
        image_paths = download_images(keywords)
        
        # 5. Transcrire l'audio
        print("\n📝 Transcription de l'audio...")
        transcription = transcribe_audio(audio_path)
        
        # 6. Créer la vidéo
        video_path = create_video(image_paths, audio_path, transcription)
        
        print("\n✨ Production terminée avec succès !")
        print(f"📹 Vidéo disponible : {video_path}")
        
    except Exception as e:
        print(f"\n❌ Erreur : {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
