#!/usr/bin/env python3
"""
Rendu de sous-titres avec PIL/Pillow pour contourner les bugs de MoviePy TextClip.
PIL garantit que les descenders (y, g, p, q) ne sont JAMAIS coupés.
"""
from PIL import Image, ImageDraw, ImageFont
from moviepy.video.VideoClip import ImageClip, VideoClip
import numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import functools


# Cache pour les polices chargées (évite de recharger à chaque sous-titre)
_font_cache = {}

# Pool de threads pour création parallèle des images
_image_pool = None


def get_image_pool():
    """Récupère ou crée le pool de threads pour création d'images."""
    global _image_pool
    if _image_pool is None:
        _image_pool = ThreadPoolExecutor(max_workers=4)
    return _image_pool


def get_cached_font(font_path, font_size):
    """Récupère une police du cache ou la charge."""
    cache_key = (font_path, font_size)
    if cache_key not in _font_cache:
        try:
            _font_cache[cache_key] = ImageFont.truetype(font_path, font_size)
        except Exception as e:
            print(f"⚠️  Erreur chargement police {font_path}: {e}")
            _font_cache[cache_key] = ImageFont.load_default()
    return _font_cache[cache_key]


def create_subtitle_image_pil(
    text,
    font_path,
    font_size,
    color,
    stroke_color,
    stroke_width,
    image_size,
    bg_color=None,
    bg_opacity=0.7
):
    """
    Crée une image de sous-titre avec PIL/Pillow.
    
    Args:
        text: Le texte à afficher
        font_path: Chemin vers la police
        font_size: Taille de la police
        color: Couleur du texte (tuple RGB ou nom)
        stroke_color: Couleur du contour (tuple RGB ou nom)
        stroke_width: Épaisseur du contour
        image_size: Tuple (width, height) de l'image
        bg_color: Couleur de fond optionnelle (tuple RGB ou nom)
        bg_opacity: Opacité du fond (0.0-1.0)
    
    Returns:
        numpy array RGBA de l'image
    """
    width, height = image_size
    
    # SOLUTION DÉFINITIVE: Créer image de TAILLE COMPLÈTE de la vidéo
    # Plus de problème de hauteur fixe qui coupe le texte
    # L'image fait 1920px de haut, le texte sera TOUJOURS visible complet
    
    # Créer image transparente RGBA de la TAILLE COMPLÈTE
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    
    draw = ImageDraw.Draw(img)
    
    # Charger la police depuis le cache (BEAUCOUP plus rapide)
    font = get_cached_font(font_path, font_size)
    
    # Convertir couleurs en RGB si ce sont des noms
    def color_to_rgb(col):
        if isinstance(col, str):
            color_map = {
                'white': (255, 255, 255),
                'black': (0, 0, 0),
                'red': (255, 0, 0),
                'yellow': (255, 255, 0),
                'blue': (0, 0, 255),
                'green': (0, 255, 0)
            }
            return color_map.get(col.lower(), (255, 255, 255))
        return col
    
    text_color = color_to_rgb(color)
    outline_color = color_to_rgb(stroke_color)
    
    # Obtenir la bounding box du texte
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # POSITIONNEMENT SIMPLE: Centre horizontal, centre vertical dans la vidéo
    # On place le texte au CENTRE de la vidéo (pas au centre de l'image)
    # L'image fait 1920px de haut, on centre le texte à height//2 (960px)
    x = (width - text_width) // 2 - bbox[0]
    y = (height // 2) - (text_height // 2) - bbox[1]
    
    # Ajouter fond si spécifié
    if bg_color:
        bg_rgb = color_to_rgb(bg_color)
        # Calculer alpha de l'opacité
        bg_alpha = int(bg_opacity * 255)
        
        # Rectangle autour du texte avec padding
        padding = 20
        rect_coords = [
            x + bbox[0] - padding,
            y + bbox[1] - padding,
            x + bbox[2] + padding,
            y + bbox[3] + padding
        ]
        draw.rectangle(rect_coords, fill=(*bg_rgb, bg_alpha))
    
    # Dessiner le texte avec contour (PIL gère PARFAITEMENT les descenders)
    draw.text(
        (x, y),
        text,
        font=font,
        fill=(*text_color, 255),  # Alpha 255 = opaque
        stroke_width=stroke_width,
        stroke_fill=(*outline_color, 255)
    )
    
    # Convertir en numpy array pour MoviePy
    return np.array(img)


def create_pil_subtitle_clip(
    text,
    duration,
    start_time,
    font_path,
    font_size,
    color,
    stroke_color,
    stroke_width,
    video_size,
    position='center',
    bg_color=None,
    bg_opacity=0.7
):
    """
    Crée un ImageClip de sous-titre en utilisant PIL.
    
    Returns:
        ImageClip configuré et positionné
    """
    # Créer l'image avec PIL
    img_array = create_subtitle_image_pil(
        text=text,
        font_path=font_path,
        font_size=font_size,
        color=color,
        stroke_color=stroke_color,
        stroke_width=stroke_width,
        image_size=video_size,
        bg_color=bg_color,
        bg_opacity=bg_opacity
    )
    
    # Utiliser VideoClip avec make_frame au lieu de ImageClip (BEAUCOUP plus rapide)
    from moviepy.video.VideoClip import VideoClip
    
    def make_frame(t):
        return img_array
    
    clip = VideoClip(make_frame, duration=duration)
    clip = clip.with_start(start_time)
    
    # IMPORTANT: Position à (0, 0) car le texte est déjà positionné dans l'image
    # L'image fait la taille complète de la vidéo (1080x1920)
    clip = clip.with_position((0, 0))
    
    return clip


def create_pil_subtitle_clips_batch(subtitle_data_list):
    """
    Crée plusieurs clips de sous-titres en parallèle pour meilleures performances.
    
    Args:
        subtitle_data_list: Liste de dicts avec keys: text, duration, start_time, 
                           font_path, font_size, color, stroke_color, stroke_width,
                           video_size, position, bg_color, bg_opacity
    
    Returns:
        Liste de clips créés
    """
    pool = get_image_pool()
    
    # Créer les images PIL en parallèle
    def create_single_image(data):
        return create_subtitle_image_pil(
            text=data['text'],
            font_path=data['font_path'],
            font_size=data['font_size'],
            color=data['color'],
            stroke_color=data['stroke_color'],
            stroke_width=data['stroke_width'],
            image_size=data['video_size'],
            bg_color=data.get('bg_color'),
            bg_opacity=data.get('bg_opacity', 0.7)
        )
    
    print(f"    Création parallèle de {len(subtitle_data_list)} images...", flush=True)
    img_arrays = list(pool.map(create_single_image, subtitle_data_list))
    print(f"    ✓ Images créées, assemblage des clips...", flush=True)
    
    # Créer les clips VideoClip rapidement
    clips = []
    for i, (img_array, data) in enumerate(zip(img_arrays, subtitle_data_list)):
        def make_frame(t, img=img_array):
            return img
        
        clip = VideoClip(make_frame, duration=data['duration'])
        clip = clip.with_start(data['start_time'])
        clip = clip.with_position((0, 0))
        clips.append(clip)
        
        if (i + 1) % 50 == 0:
            print(f"    Assemblage: {i + 1}/{len(subtitle_data_list)}", flush=True)
    
    return clips
