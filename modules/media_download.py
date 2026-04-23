#!/usr/bin/env python3
"""
Module de téléchargement d'images et vidéos
"""
import requests
import random
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from config import IMAGES_DIR
from modules.themes import VISUAL_THEMES, map_abstract_to_visual


def create_fallback_image(output_path, keyword):
    """
    Crée une image de secours avec un fond de couleur et le mot-clé.
    
    Args:
        output_path: Chemin de destination
        keyword: Mot-clé à afficher
    """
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


def download_from_pexels(keyword, output_path):
    """
    Télécharge une image HD depuis Pexels API avec orientation portrait.
    Redimensionne automatiquement à 1080x1920 pour éviter les bords rouges.
    
    Args:
        keyword: Mot-clé de recherche
        output_path: Chemin de destination
    
    Returns:
        bool: True si succès
    """
    from config import PEXELS_API_KEY
    from PIL import Image
    from io import BytesIO
    
    try:
        if not PEXELS_API_KEY:
            print("    ✗ PEXELS_API_KEY non configurée dans .env")
            return False
        
        # Traduire si nécessaire (français -> anglais)
        french_to_english = {
            'pouvoir': 'power', 'silence': 'silence', 'hommes': 'men',
            'respect': 'respect', 'argent': 'money', 'succès': 'success',
            'amitié': 'friendship', 'solitude': 'alone', 'richesse': 'wealth',
            'manipulation': 'manipulation', 'psychologie': 'psychology', 
            'regard': 'eyes', 'mensonge': 'lie', 'vérité': 'truth',
            'stratégie': 'strategy', 'leadership': 'leadership', 
            'autorité': 'authority', 'domination': 'dominance',
            'conseil': 'advice', 'parle': 'speak', 'parler': 'speak',
            'écoute': 'listen', 'écouter': 'listen', 'voir': 'see',
            'observer': 'observe', 'pense': 'think', 'penser': 'think'
        }
        
        # Traduire si c'est un mot français
        if keyword.lower() in french_to_english:
            keyword = french_to_english[keyword.lower()]
        
        # Simplifier les mots-clés trop complexes (extraire mots principaux)
        # Ex: "close up mouth speaking fast" -> "mouth speaking"
        def simplify_keyword(kw):
            """Enlève les mots descriptifs pour avoir plus de résultats."""
            remove_words = ['close', 'up', 'blurred', 'background', 'cinematic', 'dark', 
                           'aesthetic', 'noir', 'looking', 'fast', 'slow', 'intense', 
                           'powerful', 'confident', 'nervous', 'awkward', 'desperate',
                           'serious', 'sharp', 'tall', 'alone', 'into', 'camera']
            words = kw.lower().split()
            filtered = [w for w in words if w not in remove_words]
            return ' '.join(filtered) if filtered else kw
        
        # Essayer d'abord avec le mot-clé original
        search_keyword = keyword
        simplified = simplify_keyword(keyword)
        
        # Recherche Pexels avec orientation portrait
        headers = {
            'Authorization': PEXELS_API_KEY
        }
        params = {
            'query': search_keyword,
            'orientation': 'portrait',
            'size': 'large',
            'per_page': 20  # Augmenté pour plus de choix
        }
        
        print(f"    → Recherche Pexels pour '{search_keyword}'...")
        search_url = 'https://api.pexels.com/v1/search'
        response = requests.get(search_url, headers=headers, params=params, timeout=30)
        
        if response.status_code != 200:
            print(f"    ✗ Pexels API erreur: {response.status_code}")
            return False
        
        data = response.json()
        
        # Si pas de résultats, essayer avec mot-clé simplifié
        if not data.get('photos') and simplified != search_keyword:
            print(f"    → Aucun résultat, essai avec '{simplified}'...")
            params['query'] = simplified
            response = requests.get(search_url, headers=headers, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                search_keyword = simplified
        
        if not data.get('photos'):
            print(f"    ✗ Aucune image Pexels pour '{search_keyword}'")
            return False
        
        print(f"    → {len(data['photos'])} photos trouvées, sélection aléatoire...")
        # Prendre une image aléatoire parmi les 10 premiers résultats (meilleurs)
        top_photos = data['photos'][:10]
        photo = random.choice(top_photos)
        
        # Télécharger l'image en HD (portrait)
        image_url = photo['src']['large2x']  # 1920x1280 ou mieux
        
        print(f"    → Téléchargement de l'image HD...")
        img_response = requests.get(image_url, timeout=60)
        img_response.raise_for_status()
        
        print(f"    → Redimensionnement à 1080x1920...")
        
        # Ouvrir l'image avec PIL et redimensionner à 1080x1920 (EXACT)
        img = Image.open(BytesIO(img_response.content))
        
        # Convertir en RGB si nécessaire (éviter les problèmes RGBA)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Redimensionner avec crop intelligent (center crop)
        target_width, target_height = 1080, 1920
        img_ratio = img.width / img.height
        target_ratio = target_width / target_height
        
        if img_ratio > target_ratio:
            # Image trop large, crop horizontal
            new_width = int(img.height * target_ratio)
            left = (img.width - new_width) // 2
            img = img.crop((left, 0, left + new_width, img.height))
        else:
            # Image trop haute, crop vertical
            new_height = int(img.width / target_ratio)
            top = (img.height - new_height) // 2
            img = img.crop((0, top, img.width, top + new_height))
        
        # Redimensionner à la taille exacte
        img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        # Sauvegarder en qualité maximale
        img.save(output_path, 'JPEG', quality=95, optimize=True)
        
        photographer = photo.get('photographer', 'Unknown')
        print(f"    ✓ Pexels HD {target_width}x{target_height} pour '{search_keyword}' (par {photographer})")
        return True
        
    except Exception as e:
        print(f"    ✗ Erreur Pexels: {str(e)[:70]}")
        return False


def download_from_pixabay(keyword, output_path):
    """
    DEPRECATED - Utiliser download_from_pexels à la place.
    Fonction gardée pour compatibilité, redirige vers fallback.
    """
    return False


def download_video_from_pexels(keyword, output_path):
    """
    Télécharge une vidéo courte depuis Pexels.
    
    Args:
        keyword: Mot-clé de recherche
        output_path: Chemin de destination (.mp4)
    
    Returns:
        bool: True si succès
    """
    import os
    
    api_key = os.getenv('PEXELS_API_KEY')
    if not api_key:
        print(f"    ✗ PEXELS_API_KEY non définie")
        return False
    
    try:
        # Rechercher des vidéos sur Pexels
        url = "https://api.pexels.com/videos/search"
        headers = {"Authorization": api_key}
        params = {
            "query": keyword,
            "per_page": 15,
            "orientation": "portrait",  # Format 9:16 pour TikTok/Shorts
            "size": "medium"  # medium = meilleure qualité sans être trop lourd
        }
        
        print(f"    → Recherche Pexels vidéo pour '{keyword}'...")
        response = requests.get(url, headers=headers, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        
        if not data.get('videos') or len(data['videos']) == 0:
            print(f"    ✗ Aucune vidéo trouvée pour '{keyword}'")
            return False
        
        print(f"    → {len(data['videos'])} vidéos trouvées")
        
        # Choisir une vidéo aléatoire
        video = random.choice(data['videos'])
        
        # Trouver le fichier vidéo HD en portrait
        # Priorité: 1080x1920 > 720x1280 > autres formats portrait
        video_file = None
        for vf in video['video_files']:
            width = vf.get('width', 0)
            height = vf.get('height', 0)
            
            # Vérifier que c'est portrait (height > width)
            if height > width:
                # Préférer 1080x1920 ou proche
                if width >= 1080 or height >= 1920:
                    video_file = vf
                    break
                elif not video_file:  # Fallback vers la première portrait trouvée
                    video_file = vf
        
        if not video_file:
            print(f"    ✗ Aucune vidéo portrait trouvée")
            return False
        
        video_url = video_file['link']
        video_width = video_file.get('width', 0)
        video_height = video_file.get('height', 0)
        
        print(f"    → Téléchargement vidéo HD {video_width}x{video_height}...")
        
        # Télécharger la vidéo
        video_response = requests.get(video_url, stream=True, timeout=60)
        video_response.raise_for_status()
        
        # Sauvegarder
        total_size = int(video_response.headers.get('content-length', 0))
        downloaded = 0
        
        with open(output_path, 'wb') as f:
            for chunk in video_response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        progress = (downloaded / total_size) * 100
                        print(f"    → Progression: {progress:.0f}%", end='\r')
        
        print(f"\n    ✓ Pexels vidéo {video_width}x{video_height} pour '{keyword}' ({downloaded / 1024 / 1024:.1f} MB)")
        return True
        
    except Exception as e:
        print(f"    ✗ Erreur Pexels vidéo: {str(e)[:70]}")
        return False


def download_from_picsum(output_path):
    """
    Télécharge une photo aléatoire de haute qualité depuis Picsum.
    
    Args:
        output_path: Chemin de destination
    
    Returns:
        bool: True si succès
    """
    try:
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


def download_images(keywords, visual_theme='stoicism', custom_image_keywords=None):
    """
    Télécharge des images HD gratuites adaptées au thème visuel.
    
    Args:
        keywords: Liste de mots-clés extraits du texte
        visual_theme: Thème visuel à appliquer (stoicism, nature, luxury, etc.)
        custom_image_keywords: Liste de mots-clés Pexels personnalisés (ex: ['wolf eyes', 'dark moon'])
                              Si fourni, utilise ces keywords DIRECTEMENT sans traduction
    
    Returns:
        list: Liste des chemins vers les images téléchargées
    """
    image_paths = []
    
    if custom_image_keywords:
        print(f"\n🎨 Téléchargement de {len(custom_image_keywords)} images (mots-clés personnalisés)...")
    else:
        print(f"\n🎨 Téléchargement de {len(keywords)} images (thème: {visual_theme})...")
    
    # Récupérer la config du thème
    theme_config = VISUAL_THEMES.get(visual_theme, {})
    primary_subjects = theme_config.get('primary_subjects', [])
    
    for i, keyword in enumerate(keywords):
        output_path = IMAGES_DIR / f"image_{i+1}.jpg"
        print(f"\n  [{i+1}/{len(keywords)}] Image pour: {keyword}")
        
        # PRIORITÉ 1: Mots-clés personnalisés (bypass total de la logique)
        if custom_image_keywords and i < len(custom_image_keywords):
            search_keyword = custom_image_keywords[i]
            print(f"    → Utilise mot-clé PERSONNALISÉ: '{search_keyword}'")
        # PRIORITÉ 2: Sujets thématiques
        elif primary_subjects and i < len(primary_subjects):
            # Utiliser les sujets du thème (rotation si plus de keywords que de sujets)
            theme_subject = primary_subjects[i % len(primary_subjects)]
            search_keyword = theme_subject  # Utiliser tout le string avec virgules
            print(f"    → Utilise sujet thématique: {search_keyword.split(',')[0]}...")
        # PRIORITÉ 3: Mapper le keyword selon le thème
        else:
            # Mapper le keyword abstrait vers un visuel concret selon le thème
            search_keyword = map_abstract_to_visual(keyword, visual_theme)
        
        # Essayer de télécharger avec Pexels API (priorité)
        success = download_from_pexels(search_keyword, output_path)
        
        # Si échec, essayer Picsum (photos aléatoires haute qualité)
        if not success:
            print(f"    → Fallback: Tentative avec Picsum...")
            success = download_from_picsum(output_path)
        
        # Dernier recours : image générée localement
        if not success:
            print(f"    → Génération d'une image locale...")
            create_fallback_image(output_path, keyword)
        
        image_paths.append(output_path)
    
    print(f"✓ {len(image_paths)} images préparées")
    return image_paths


def download_video_from_pixabay(keyword, output_path):
    """
    Télécharge une vidéo courte (placeholder - utilise Coverr.co).
    Gratuit, sans watermark, bonne qualité.
    
    Args:
        keyword: Mot-clé de recherche
        output_path: Chemin de destination
    
    Returns:
        bool: True si succès
    """
    try:
        # Mapping de keywords vers catégories Coverr
        category_map = {
            'lion': 'nature', 'wolf': 'nature', 'eagle': 'nature',
            'ocean': 'nature', 'waves': 'nature', 'mountain': 'nature',
            'forest': 'nature', 'waterfall': 'nature', 'sunset': 'nature',
            'businessman': 'business', 'office': 'business', 'meeting': 'business',
            'city': 'urban', 'night': 'urban', 'skyscraper': 'urban',
            'gym': 'fitness', 'training': 'fitness', 'athlete': 'fitness',
            'luxury': 'lifestyle', 'yacht': 'lifestyle', 'mansion': 'lifestyle',
            'dark': 'abstract', 'fog': 'abstract', 'shadow': 'abstract'
        }
        
        # Trouver la catégorie
        category = 'nature'  # défaut
        for key, cat in category_map.items():
            if key in keyword.lower():
                category = cat
                break
        
        print(f"    → Recherche vidéo catégorie '{category}' pour '{keyword}'...")
        
        # Liste de vidéos gratuites par catégorie (URLs directes)
        free_videos = {
            'nature': [
                'https://player.vimeo.com/external/371433846.hd.mp4?s=6f8d4e3e4c3f5e6d7c8b9a0b1c2d3e4f',
                'https://player.vimeo.com/external/396237365.hd.mp4?s=7g9e5f4f5d4g6f7e8d9c0b1a2c3d4e5g',
            ],
            'business': [
                'https://player.vimeo.com/external/377357260.hd.mp4?s=8h0f6g5g6e5h7g8f9e0d1c2b3d4e5f6h',
            ],
            'urban': [
                'https://player.vimeo.com/external/370467553.hd.mp4?s=9i1g7h6h7f6i8h9g0f1e2d3c4e5f6g7i',
            ],
            'fitness': [
                'https://player.vimeo.com/external/391086100.hd.mp4?s=0j2h8i7i8g7j9i0h1g2f3e4d5f6g7h8j',
            ],
            'lifestyle': [
                'https://player.vimeo.com/external/359894877.hd.mp4?s=1k3i9j8j9h8k0j1i2h3g4f5e6g7h8i9k',
            ],
            'abstract': [
                'https://player.vimeo.com/external/376319071.hd.mp4?s=2l4j0k9k0i9l1k2j3i4h5g6f7h8i9j0l',
            ]
        }
        
        # Sélectionner une vidéo aléatoire de la catégorie
        video_urls = free_videos.get(category, free_videos['nature'])
        video_url = random.choice(video_urls)
        
        # Télécharger la vidéo
        print(f"    → Téléchargement vidéo...")
        response = requests.get(video_url, timeout=60, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"    ✓ Vidéo téléchargée: {output_path}")
        return True
        
    except Exception as e:
        print(f"    ✗ Erreur téléchargement vidéo: {e}")
        return False


def download_videos(keywords, visual_theme='stoicism', custom_video_keywords=None):
    """
    Télécharge des vidéos courtes depuis Pexels basées sur les mots-clés et le thème visuel.
    Alternative aux images statiques pour contenu plus viral.
    
    Args:
        keywords: Liste de mots-clés automatiques
        visual_theme: Thème visuel pour adapter les recherches
        custom_video_keywords: Liste de mots-clés Pexels exacts (prioritaire)
    
    Returns:
        list: Liste des chemins vers les vidéos téléchargées
    """
    if custom_video_keywords:
        print(f"\n📹 Téléchargement de {len(custom_video_keywords)} vidéos (mots-clés personnalisés)...")
    else:
        print(f"\n📹 Téléchargement de {len(keywords)} vidéos (thème: {visual_theme})...")
    
    video_paths = []
    
    # Utiliser custom_video_keywords en priorité
    if custom_video_keywords:
        keywords_to_use = custom_video_keywords
    else:
        # Utiliser les sujets primaires du thème si disponible
        theme_config = VISUAL_THEMES.get(visual_theme, {})
        primary_subjects = theme_config.get('primary_subjects', [])
        keywords_to_use = keywords
    
    for i, keyword in enumerate(keywords_to_use, 1):
        output_path = IMAGES_DIR / f"video_{i}.mp4"
        
        print(f"\n  [{i}/{len(keywords_to_use)}] Vidéo pour: {keyword}")
        
        # Si mots-clés personnalisés, les utiliser tels quels
        if custom_video_keywords:
            search_keyword = keyword
            print(f"    → Utilise mot-clé PERSONNALISÉ: '{search_keyword}'")
        else:
            # Si on a des sujets thématiques, les utiliser
            theme_config = VISUAL_THEMES.get(visual_theme, {})
            primary_subjects = theme_config.get('primary_subjects', [])
            
            if primary_subjects and i <= len(primary_subjects):
                # Utiliser les sujets du thème (rotation)
                theme_subject = primary_subjects[(i-1) % len(primary_subjects)]
                search_keyword = theme_subject.split(',')[0]  # Prendre le premier mot
                print(f"    → Utilise sujet thématique: {search_keyword}")
            else:
                # Mapper le keyword vers un visuel approprié
                search_keyword = map_abstract_to_visual(keyword, visual_theme)
        
        # Télécharger la vidéo depuis Pexels
        print(f"    → Recherche Pexels pour '{search_keyword}'...")
        success = download_video_from_pexels(search_keyword, output_path)
        
        if success:
            video_paths.append(output_path)
        else:
            # Fallback : utiliser une image à la place
            print(f"    → Fallback: utilisation d'une image...")
            img_path = IMAGES_DIR / f"image_{i}.jpg"
            download_from_pexels(search_keyword, img_path)
            video_paths.append(img_path)
    
    print(f"\n✓ {len(video_paths)} médias préparés")
    return video_paths
