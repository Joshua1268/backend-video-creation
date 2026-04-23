#!/usr/bin/env python3
"""
Module de création et montage vidéo
"""
from moviepy import (
    VideoFileClip, AudioFileClip, ImageClip, CompositeVideoClip,
    CompositeAudioClip, TextClip, concatenate_videoclips
)
from pathlib import Path
from config import (
    WIDTH, HEIGHT, FPS,
    SUBTITLE_FONT, SUBTITLE_SIZE, SUBTITLE_COLOR,
    SUBTITLE_STROKE_COLOR, SUBTITLE_STROKE_WIDTH,
    BACKGROUND_MUSIC_VOLUME, OUTPUT_DIR, MUSIC_DIR
)
from modules.subtitle_renderer import create_pil_subtitle_clip, create_pil_subtitle_clips_batch
from modules.music import get_free_background_music, get_music_from_url


def apply_ken_burns_effect(image_path, duration, direction='zoom_in', zoom_speed=0.1):
    """
    Applique un effet Ken Burns (zoom) sur une image.
    
    Args:
        image_path: Chemin vers l'image
        duration: Durée du clip
        direction: 'zoom_in' ou 'zoom_out'
        zoom_speed: Vitesse du zoom (0.01=très lent, 0.5=très rapide, défaut=0.1)
    
    Returns:
        ImageClip: Clip avec effet Ken Burns
    """
    clip = ImageClip(str(image_path), duration=duration)
    
    # Redimensionner pour que l'image remplisse l'écran
    clip = clip.resized(height=HEIGHT)
    if clip.w < WIDTH:
        clip = clip.resized(width=WIDTH)
    
    # Centrer l'image
    clip = clip.with_position(('center', 'center'))
    
    # Effet de zoom (zoom_speed contrôle l'intensité)
    if direction == 'zoom_in':
        zoom = lambda t: 1 + zoom_speed * (t / duration)
    else:
        zoom = lambda t: (1 + zoom_speed) - zoom_speed * (t / duration)
    
    clip = clip.resized(lambda t: zoom(t))
    
    return clip


def apply_ken_burns_effect_custom(image_path, duration, direction, width, height, zoom_speed=0.1):
    """
    Applique un effet Ken Burns avec dimensions personnalisées.
    
    Args:
        image_path: Chemin vers l'image
        duration: Durée du clip
        direction: 'zoom_in' ou 'zoom_out'
        width: Largeur de la vidéo
        height: Hauteur de la vidéo
        zoom_speed: Vitesse du zoom (0.01=très lent, 0.5=très rapide, défaut=0.1)
    
    Returns:
        ImageClip: Clip avec effet Ken Burns
    """
    clip = ImageClip(str(image_path), duration=duration)
    
    # Redimensionner pour que l'image remplisse l'écran
    clip = clip.resized(height=height)
    if clip.w < width:
        clip = clip.resized(width=width)
    
    # Centrer l'image
    clip = clip.with_position(('center', 'center'))
    
    # Effet de zoom (zoom_speed contrôle l'intensité)
    if direction == 'zoom_in':
        zoom = lambda t: 1 + zoom_speed * (t / duration)
    else:
        zoom = lambda t: (1 + zoom_speed) - zoom_speed * (t / duration)
    
    clip = clip.resized(lambda t: zoom(t))
    
    return clip


def create_subtitle_clips(transcription, video_duration):
    """
    Crée les clips de sous-titres mot par mot (configuration par défaut).
    
    Args:
        transcription: Résultat de transcription Whisper
        video_duration: Durée totale de la vidéo
    
    Returns:
        list: Liste de clips de sous-titres
    """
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
            
            # Durée minimale de 0.3s pour les mots courts (garantit visibilité)
            duration = max(end - start, 0.3)
            
            # SOLUTION DÉFINITIVE: PIL/Pillow pour le rendu des sous-titres
            # PIL gère PARFAITEMENT les descenders (y, g, p, q) sans AUCUN bug
            # Plus besoin de workarounds avec method='caption' ou margins
            txt_clip = create_pil_subtitle_clip(
                text=word,
                duration=duration,
                start_time=start,  # Pas de décalage ici
                font_path=SUBTITLE_FONT,
                font_size=SUBTITLE_SIZE,
                color=SUBTITLE_COLOR,
                stroke_color=SUBTITLE_STROKE_COLOR,
                stroke_width=SUBTITLE_STROKE_WIDTH,
                video_size=(WIDTH, HEIGHT),
                position='center',
                bg_color=None,  # Pas de fond par défaut
                bg_opacity=0.7
            )
            
            subtitle_clips.append(txt_clip)
    
    print(f"✓ {len(subtitle_clips)} sous-titres créés")
    return subtitle_clips


def create_subtitle_clips_with_config(transcription, video_duration, config, video_width, video_height, cover_text=None, subtitle_offset=0.0):
    """
    Crée les clips de sous-titres avec configuration personnalisée.
    
    Args:
        transcription: Résultat de transcription Whisper
        video_duration: Durée totale de la vidéo
        config: Configuration des sous-titres (SubtitleConfig)
        video_width: Largeur de la vidéo
        video_height: Hauteur de la vidéo
        cover_text: Texte de couverture (ajouté comme premier sous-titre 0-0.1s)
    
    Returns:
        list: Liste de clips de sous-titres
    """
    subtitle_clips = []
    
    # Ajouter le cover_text comme premier "sous-titre" si présent
    if cover_text:
        print(f"  📸 Ajout cover_text: '{cover_text}' (0.0-0.1s)")
        cover_clip = create_pil_subtitle_clip(
            text=cover_text,
            duration=0.1,
            start_time=0.0,
            font_path=config.font,
            font_size=100,  # Plus grand que les sous-titres normaux
            color='white',
            stroke_color='black',
            stroke_width=8,
            video_size=(video_width, video_height),
            position='center',
            bg_color='black',  # Fond noir pour visibilité
            bg_opacity=0.7  # Semi-transparent
        )
        subtitle_clips.append(cover_clip)
        print(f"  ✓ Cover_text créé avec fond noir")
    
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
        
        print(f"  🔍 Traitement segment avec {len(segment.get('words', []))} mots...")
        
        if config.word_by_word:
            # Affichage mot par mot
            words_list = []
            for word_info in segment['words']:
                word = word_info['word'].strip()
                start = word_info['start']
                end = word_info['end']
                
                if start >= video_duration:
                    break
                
                words_list.append({'word': word, 'start': start, 'end': end})
            
            # Créer les clips en évitant les chevauchements
            total_words = len(words_list)
            print(f"    Création de {total_words} sous-titres en mode BATCH...", flush=True)
            
            # Préparer les données pour création parallèle
            batch_data = []
            for i, word_info in enumerate(words_list):
                word = word_info['word']
                start = word_info['start']
                end = word_info['end']
                
                # Durée naturelle du mot
                natural_duration = end - start
                
                # Si le mot est très court, on étend sa durée MAIS sans dépasser le mot suivant
                min_duration = 0.3
                if natural_duration < min_duration:
                    # Vérifier s'il y a un mot suivant
                    if i + 1 < len(words_list):
                        next_start = words_list[i + 1]['start']
                        # La durée max = temps avant le mot suivant
                        max_duration = next_start - start
                        duration = min(min_duration, max_duration)
                    else:
                        # Dernier mot, on peut étendre sans problème
                        duration = min_duration
                else:
                    duration = natural_duration
                
                batch_data.append({
                    'text': word,
                    'duration': duration,
                    'start_time': start + subtitle_offset,  # Décalage pour éviter superposition avec cover_text
                    'font_path': config.font,
                    'font_size': config.font_size,
                    'color': config.color,
                    'stroke_color': config.stroke_color,
                    'stroke_width': config.stroke_width,
                    'video_size': (video_width, video_height),
                    'position': config.position,
                    'bg_color': config.bg_color,
                    'bg_opacity': config.bg_opacity
                })
            
            # Créer tous les clips en parallèle (RAPIDE!)
            word_clips = create_pil_subtitle_clips_batch(batch_data)
            subtitle_clips.extend(word_clips)
            print(f"    ✓ {len(word_clips)} sous-titres créés", flush=True)
        else:
            # Affichage par phrase/segment - AUSSI avec PIL pour éviter bugs
            text = segment['text'].strip()
            start = segment['start']
            end = segment['end']
            
            if start >= video_duration:
                break
            
            # Utiliser PIL même pour les segments/phrases
            txt_clip = create_pil_subtitle_clip(
                text=text,
                duration=end - start,
                start_time=start,
                font_path=config.font,
                font_size=config.font_size,
                color=config.color,
                stroke_color=config.stroke_color,
                stroke_width=config.stroke_width,
                video_size=(video_width, video_height),
                position=config.position,
                bg_color=config.bg_color,
                bg_opacity=config.bg_opacity
            )
            
            subtitle_clips.append(txt_clip)
    
    print(f"✓ {len(subtitle_clips)} sous-titres créés")
    return subtitle_clips


def create_seamless_loop(video_clip, transition_duration=1.5):
    """
    Crée une boucle parfaite en ajoutant le début de la vidéo à la fin avec un fondu croisé.
    
    ATTENTION: Cette fonction est LENTE (CompositeVideoClip recompose chaque frame).
    Pour des vidéos TikTok/YouTube Shorts, il est souvent préférable de laisser
    la plateforme gérer la boucle automatiquement (enable_loop=false).
    
    Args:
        video_clip: Le clip vidéo à boucler
        transition_duration: Durée de la transition en secondes (défaut 1.5s)
    
    Returns:
        VideoClip: Vidéo avec boucle parfaite
    """
    print(f"    ⚠️  ATTENTION: Cette opération peut prendre 1-2 minutes...")
    
    # Extraire le début pour créer la transition de boucle
    loop_start_segment = video_clip.subclipped(0, transition_duration)
    
    # Positionner ce segment à la fin avec un démarrage avant la fin de la vidéo
    # pour créer un chevauchement (crossfade)
    overlap_start = video_clip.duration - transition_duration
    
    # Version de début (fade in) - on l'ajoute à la fin
    loop_segment = loop_start_segment.with_start(overlap_start)
    
    # Composer les deux clips pour créer le crossfade
    final_clip = CompositeVideoClip([video_clip, loop_segment])
    
    # Ajuster la durée totale
    final_clip = final_clip.with_duration(video_clip.duration + transition_duration)
    
    print(f"    ✓ Boucle parfaite créée ({transition_duration}s de transition)")
    
    return final_clip


def create_video(image_paths, audio_path, transcription):
    """
    Crée la vidéo finale avec montage (configuration par défaut).
    
    Args:
        image_paths: Liste des chemins vers les images
        audio_path: Chemin vers l'audio
        transcription: Résultat de transcription Whisper
    
    Returns:
        Path: Chemin vers la vidéo créée
    """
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
    
    # Composer la vidéo de base avec tous les clips
    print("  Assemblage des clips...")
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
    """
    Crée la vidéo finale avec configuration personnalisée.
    
    Args:
        image_paths: Liste des chemins vers les images/vidéos
        audio_path: Chemin vers l'audio
        transcription: Résultat de transcription Whisper
        subtitle_config: Configuration des sous-titres
        video_config: Configuration vidéo
        output_path: Chemin de sortie pour la vidéo
    
    Returns:
        Path: Chemin vers la vidéo créée
    """
    print("\n🎬 Création de la vidéo...")
    
    # Charger l'audio
    audio = AudioFileClip(str(audio_path))
    total_duration = audio.duration
    
    # Calculer la durée par image
    num_images = len(image_paths)
    duration_per_image = total_duration / num_images
    
    # Détecter si on a des vidéos ou des images
    has_videos = any(str(path).endswith(('.mp4', '.mov', '.avi', '.webm')) for path in image_paths)
    
    # Créer les clips
    if video_config.apply_ken_burns and not has_videos:
        # Ken Burns seulement pour les images
        print("  Application des effets Ken Burns sur les images...")
        image_clips = []
        for i, img_path in enumerate(image_paths):
            direction = 'zoom_in' if i % 2 == 0 else 'zoom_out'
            clip = apply_ken_burns_effect_custom(
                img_path, duration_per_image, direction,
                video_config.width, video_config.height,
                zoom_speed=video_config.ken_burns_zoom_speed
            )
            clip = clip.with_start(i * duration_per_image)
            image_clips.append(clip)
    else:
        if has_videos:
            print("  Chargement et découpage des vidéos...")
        else:
            print("  Création des clips d'images...")
        
        image_clips = []
        for i, media_path in enumerate(image_paths):
            # Vérifier si c'est une vidéo ou une image
            if str(media_path).endswith(('.mp4', '.mov', '.avi', '.webm')):
                # C'est une vidéo
                video_clip = VideoFileClip(str(media_path))
                
                # Ajuster la durée
                if video_clip.duration > duration_per_image:
                    # Vidéo plus longue: prendre un extrait aléatoire
                    import random
                    max_start = video_clip.duration - duration_per_image
                    start_time = random.uniform(0, max(0, max_start))
                    video_clip = video_clip.subclipped(start_time, start_time + duration_per_image)
                else:
                    # Vidéo plus courte: boucler
                    video_clip = video_clip.looped(duration=duration_per_image)
                
                # Redimensionner pour format 9:16
                video_clip = video_clip.resized(height=video_config.height)
                if video_clip.w < video_config.width:
                    video_clip = video_clip.resized(width=video_config.width)
                
                # Couper si nécessaire pour avoir exactement les bonnes dimensions
                if video_clip.w > video_config.width:
                    # Crop horizontal (centré)
                    x_center = video_clip.w // 2
                    x1 = x_center - (video_config.width // 2)
                    x2 = x1 + video_config.width
                    video_clip = video_clip.cropped(x1=x1, x2=x2)
                
                clip = video_clip.with_position(('center', 'center'))
                clip = clip.with_start(i * duration_per_image)
                image_clips.append(clip)
            else:
                # C'est une image
                clip = ImageClip(str(media_path), duration=duration_per_image)
                clip = clip.resized(height=video_config.height)
                if clip.w < video_config.width:
                    clip = clip.resized(width=video_config.width)
                clip = clip.with_position(('center', 'center'))
                clip = clip.with_start(i * duration_per_image)
                image_clips.append(clip)
    
    # Composer la vidéo de base
    print("  Assemblage des clips...")
    # Composer la vidéo de base
    print("  Assemblage des clips...")
    video = CompositeVideoClip(image_clips, size=(video_config.width, video_config.height), bg_color=(0, 0, 0))
    video = video.with_duration(total_duration)
    
    # Déterminer si on a un cover_text
    cover_text = None
    audio_delay = 0.0
    subtitle_offset = 0.0
    if hasattr(video_config, 'cover_text') and video_config.cover_text:
        cover_text = video_config.cover_text
        audio_delay = 0.1  # Décaler l'audio de 0.1s
        subtitle_offset = 0.15  # Décaler les sous-titres de 0.15s pour éviter superposition
        print(f"  📸 Cover text activé: '{cover_text}' (audio +0.1s, sous-titres +0.15s)")
    
    # Ajouter les sous-titres (cover_text inclus comme premier sous-titre)
    print("  Ajout des sous-titres...")
    subtitle_clips = create_subtitle_clips_with_config(
        transcription,
        total_duration,
        subtitle_config,
        video_config.width,
        video_config.height,
        cover_text=cover_text,
        subtitle_offset=subtitle_offset
    )
    
    # Composer vidéo finale avec sous-titres
    if subtitle_clips:
        print(f"  Composition finale avec {len(subtitle_clips)} sous-titres...")
        video = CompositeVideoClip([video] + subtitle_clips)
    
    # Ajouter l'audio de la voix (décalé si cover_text présent)
    if audio_delay > 0:
        print(f"  🔄 Décalage audio de {audio_delay}s...")
        audio = audio.with_start(audio_delay)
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
    
    # Créer une boucle parfaite si activé
    if hasattr(video_config, 'enable_loop') and video_config.enable_loop:
        print("  🔄 Création de la boucle parfaite...")
        loop_duration = getattr(video_config, 'loop_transition_duration', 1.5)
        video = create_seamless_loop(video, loop_duration)
    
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
