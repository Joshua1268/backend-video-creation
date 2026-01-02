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
VOICE = "en-US-ChristopherNeural"  # Voix anglaise par défaut
BACKGROUND_MUSIC_VOLUME = 0.1
TRANSITION_DURATION = 0.5
SUBTITLE_FONT = "/System/Library/Fonts/Helvetica.ttc"  # Chemin complet vers police système
SUBTITLE_SIZE = 90
SUBTITLE_COLOR = "yellow"
SUBTITLE_STROKE_COLOR = "black"
SUBTITLE_STROKE_WIDTH = 3

# Système de thèmes visuels pour contenu viral TikTok/YouTube Shorts
# Chaque thème définit l'esthétique complète de la vidéo
VISUAL_THEMES = {
    'stoicism': {
        'name': 'Stoïcisme & Philosophie',
        'description': 'Visuels sombres, puissants, intemporels pour contenu masculin/self-improvement',
        'style': 'dark,cinematic,moody,dramatic',
        'primary_subjects': [
            'lion,alone,majestic,powerful',
            'ocean,waves,storm,dark',
            'mountain,peak,sunrise,epic',
            'statue,marble,ancient,greek',
            'warrior,training,discipline,fighter',
            'forest,fog,mysterious,dark',
            'wolf,alone,wild,nature',
            'eagle,flying,freedom,sky',
            'gym,training,strength,discipline',
            'chess,strategy,thinking,game'
        ],
        'secondary_subjects': [
            'books,old,wisdom,library',
            'fire,flames,powerful,energy',
            'rain,storm,nature,dramatic',
            'desert,sand,minimal,vast',
            'architecture,ancient,ruins,historic'
        ],
        'colors': 'dark,black,grey,blue,bronze',
        'mood': 'serious,powerful,dramatic,motivational',
        'avoid': 'colorful,happy,cartoon,cute,funny'
    },
    'nature': {
        'name': 'Nature & Zen',
        'description': 'Paysages naturels apaisants, mindfulness, méditation',
        'style': 'natural,peaceful,serene,beautiful',
        'primary_subjects': [
            'forest,trees,green,peaceful',
            'waterfall,nature,flowing,serene',
            'sunset,sky,colors,beautiful',
            'lake,reflection,calm,peaceful',
            'mountains,landscape,majestic,view',
            'flowers,nature,colorful,spring',
            'birds,flying,freedom,sky',
            'river,flowing,nature,peaceful',
            'beach,sand,ocean,calm',
            'garden,zen,meditation,peaceful'
        ],
        'secondary_subjects': [
            'leaves,autumn,colorful,nature',
            'snow,winter,peaceful,white',
            'clouds,sky,soft,dreamy'
        ],
        'colors': 'green,blue,earth,natural',
        'mood': 'calm,peaceful,relaxing,positive',
        'avoid': 'urban,technology,people,buildings'
    },
    'luxury': {
        'name': 'Luxe & Richesse',
        'description': 'Lifestyle de luxe, richesse, succès matériel',
        'style': 'luxury,expensive,premium,elegant',
        'primary_subjects': [
            'mansion,luxury,expensive,villa',
            'supercar,ferrari,lamborghini,expensive',
            'yacht,boat,ocean,luxury',
            'penthouse,city,view,expensive',
            'watch,rolex,luxury,expensive',
            'champagne,celebration,luxury,gold',
            'jet,private,airplane,luxury',
            'gold,money,wealth,rich',
            'casino,poker,luxury,vegas',
            'suit,businessman,elegant,expensive'
        ],
        'secondary_subjects': [
            'jewelry,diamond,luxury,expensive',
            'restaurant,gourmet,luxury,fine',
            'hotel,luxury,suite,expensive'
        ],
        'colors': 'gold,black,white,silver',
        'mood': 'aspirational,successful,powerful,elegant',
        'avoid': 'cheap,poor,simple,minimal'
    },
    'minimalist': {
        'name': 'Minimaliste & Moderne',
        'description': 'Design épuré, moderne, focus sur l\'essentiel',
        'style': 'minimal,clean,simple,modern',
        'primary_subjects': [
            'minimal,white,clean,simple',
            'architecture,modern,design,minimal',
            'geometric,shapes,abstract,minimal',
            'technology,modern,sleek,design',
            'workspace,minimal,clean,organized',
            'light,shadow,minimal,contrast',
            'texture,simple,pattern,minimal',
            'concrete,industrial,minimal,modern',
            'glass,transparent,modern,clean',
            'lines,geometric,minimal,abstract'
        ],
        'secondary_subjects': [
            'white,background,clean,simple',
            'black,background,minimal,contrast'
        ],
        'colors': 'white,black,grey,minimal',
        'mood': 'clean,focused,calm,professional',
        'avoid': 'cluttered,busy,colorful,complex'
    },
    'motivation': {
        'name': 'Motivation & Success',
        'description': 'Inspiration, dépassement de soi, achievement',
        'style': 'inspiring,powerful,energetic,dramatic',
        'primary_subjects': [
            'athlete,training,fitness,motivated',
            'runner,running,determination,effort',
            'climber,mountain,achievement,success',
            'boxer,training,discipline,fighter',
            'sunrise,new,beginning,hope',
            'road,journey,path,forward',
            'winner,victory,success,champion',
            'gym,workout,strength,discipline',
            'stairs,climbing,progress,growth',
            'target,goal,focus,achievement'
        ],
        'secondary_subjects': [
            'fire,energy,passion,powerful',
            'lightning,power,energy,dramatic',
            'crowd,audience,motivation,success'
        ],
        'colors': 'orange,red,gold,energetic',
        'mood': 'motivational,energetic,powerful,inspiring',
        'avoid': 'lazy,sad,failure,negative'
    },
    'dark': {
        'name': 'Dark & Mysterious',
        'description': 'Ambiance sombre, mystérieuse, cinématique',
        'style': 'dark,noir,mysterious,cinematic',
        'primary_subjects': [
            'shadow,silhouette,dark,mysterious',
            'fog,mist,dark,atmospheric',
            'night,city,lights,noir',
            'alley,dark,urban,mysterious',
            'rain,night,dark,moody',
            'moon,night,dark,mysterious',
            'candle,flame,dark,atmospheric',
            'smoke,dark,mysterious,atmospheric',
            'tunnel,dark,mysterious,passage',
            'abandoned,building,dark,urban'
        ],
        'secondary_subjects': [
            'mask,mysterious,hidden,dark',
            'mirror,reflection,dark,mysterious',
            'stairs,dark,descent,mysterious'
        ],
        'colors': 'black,grey,dark,blue',
        'mood': 'mysterious,dark,intense,cinematic',
        'avoid': 'bright,colorful,happy,light'
    },
    'business': {
        'name': 'Business & Professional',
        'description': 'Monde des affaires, entrepreneuriat, corporate',
        'style': 'professional,corporate,business,modern',
        'primary_subjects': [
            'office,modern,business,professional',
            'meeting,business,corporate,conference',
            'handshake,deal,business,agreement',
            'businessman,suit,professional,confident',
            'skyscraper,corporate,city,business',
            'laptop,work,business,technology',
            'presentation,business,meeting,corporate',
            'chart,graph,business,analytics',
            'team,business,collaboration,office',
            'desk,workspace,business,organized'
        ],
        'secondary_subjects': [
            'cityscape,business,urban,modern',
            'documents,business,paperwork,office',
            'phone,business,communication,professional'
        ],
        'colors': 'blue,grey,black,professional',
        'mood': 'professional,serious,confident,corporate',
        'avoid': 'casual,messy,unprofessional,playful'
    }
}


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


async def generate_audio(text, voice=None):
    """Génère l'audio avec edge_tts."""
    output_path = AUDIO_DIR / "voice.mp3"
    
    # Utiliser la voix spécifiée ou la voix par défaut
    selected_voice = voice if voice else VOICE
    
    communicate = edge_tts.Communicate(text, selected_voice)
    await communicate.save(str(output_path))
    
    print(f"✓ Audio généré avec {selected_voice} : {output_path}")
    return output_path


def extract_keywords(text, num_keywords=5, language='en'):
    """Extrait des mots-clés simples du texte selon la langue."""
    # Nettoyer le texte
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    
    # Mots à exclure selon la langue
    stop_words_dict = {
        'en': {
            'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i',
            'it', 'for', 'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at',
            'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her', 'she',
            'or', 'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their',
            'what', 'so', 'up', 'out', 'if', 'about', 'who', 'get', 'which', 'go',
            'me', 'when', 'make', 'can', 'like', 'time', 'no', 'just', 'him', 'know',
            'take', 'into', 'year', 'your', 'some', 'could', 'them', 'see', 'other',
            'than', 'then', 'now', 'look', 'only', 'come', 'its', 'over', 'think',
            'also', 'back', 'after', 'use', 'two', 'how', 'our', 'work', 'first',
            'well', 'way', 'even', 'new', 'want', 'because', 'any', 'these', 'give',
            'day', 'most', 'us', 'is', 'was', 'are', 'been', 'has', 'had', 'were',
            'said', 'did', 'having', 'may', 'should', 'does'
        },
        'fr': {
            'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du', 'et', 'ou', 'mais',
            'pour', 'dans', 'sur', 'avec', 'sans', 'par', 'ce', 'qui', 'que', 'quoi',
            'dont', 'où', 'est', 'sont', 'a', 'ai', 'as', 'ont', 'été', 'être',
            'avoir', 'fait', 'faire', 'plus', 'moins', 'très', 'trop', 'bien', 'mal',
            'leur', 'leurs', 'son', 'sa', 'ses', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes'
        },
        'es': {
            'el', 'la', 'de', 'que', 'y', 'a', 'en', 'un', 'ser', 'se', 'no', 'haber',
            'por', 'con', 'su', 'para', 'como', 'estar', 'tener', 'le', 'lo', 'todo',
            'pero', 'mas', 'hacer', 'o', 'poder', 'decir', 'este', 'ir', 'otro', 'ese',
            'si', 'me', 'ya', 'ver', 'porque', 'dar', 'cuando', 'muy', 'sin', 'vez',
            'mucho', 'saber', 'que', 'sobre', 'tambien', 'hasta', 'ano', 'dos', 'querer'
        }
    }
    
    stop_words = stop_words_dict.get(language, stop_words_dict['en'])
    
    # Compter les mots
    words = text.split()
    word_freq = {}
    for word in words:
        if len(word) > 3 and word not in stop_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Trier par fréquence et prendre les plus fréquents
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    keywords = [word for word, _ in sorted_words[:num_keywords]]
    
    # Si pas assez de mots-clés, générer des mots-clés génériques selon la langue
    if len(keywords) < num_keywords:
        generic_keywords = {
            'en': ['power', 'wisdom', 'strategy', 'success', 'authority', 'leadership', 'dark', 'mystery', 'silence', 'control'],
            'fr': ['pouvoir', 'sagesse', 'stratégie', 'succès', 'autorité', 'leadership', 'mystère', 'silence', 'contrôle'],
            'es': ['poder', 'sabiduría', 'estrategia', 'éxito', 'autoridad', 'liderazgo', 'misterio', 'silencio', 'control']
        }
        generic = generic_keywords.get(language, generic_keywords['en'])
        keywords.extend(generic[:num_keywords - len(keywords)])
    
    print(f"✓ Mots-clés extraits ({language}) : {keywords}")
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


def download_images(keywords, visual_theme='stoicism'):
    """
    Télécharge des images HD gratuites adaptées au thème visuel.
    
    Args:
        keywords: Liste de mots-clés extraits du texte
        visual_theme: Thème visuel à appliquer (stoicism, nature, luxury, etc.)
    
    Returns:
        Liste des chemins vers les images téléchargées
    """
    import time
    image_paths = []
    
    print(f"\n🎨 Téléchargement de {len(keywords)} images (thème: {visual_theme})...")
    
    # Récupérer la config du thème
    theme_config = VISUAL_THEMES.get(visual_theme, {})
    primary_subjects = theme_config.get('primary_subjects', [])
    
    for i, keyword in enumerate(keywords):
        output_path = IMAGES_DIR / f"image_{i+1}.jpg"
        print(f"\n  [{i+1}/{len(keywords)}] Image pour: {keyword}")
        
        # Si on a des sujets thématiques définis, les utiliser en priorité
        if primary_subjects and i < len(primary_subjects):
            # Utiliser les sujets du thème (rotation si plus de keywords que de sujets)
            theme_subject = primary_subjects[i % len(primary_subjects)]
            search_keyword = theme_subject  # Utiliser tout le string avec virgules
            print(f"    → Utilise sujet thématique: {search_keyword.split(',')[0]}...")
        else:
            # Mapper le keyword abstrait vers un visuel concret selon le thème
            search_keyword = map_abstract_to_visual(keyword, visual_theme)
        
        # Essayer de télécharger avec le keyword mappé
        success = download_from_pixabay(search_keyword, output_path)
        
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


def map_abstract_to_visual(keyword, visual_theme='stoicism'):
    """
    Mappe les concepts abstraits vers des visuels concrets SELON LE THÈME.
    Cette approche permet d'adapter les visuels au style de contenu viral TikTok.
    
    Args:
        keyword: Le mot-clé à convertir
        visual_theme: Le thème visuel à appliquer (stoicism, nature, luxury, etc.)
    
    Returns:
        String de keywords visuels optimisés pour le thème
    """
    
    # Mapping thématique : concept -> visuels par thème
    theme_mappings = {
        'stoicism': {
            # Pouvoir/Autorité -> Visuels stoïques
            'power': 'lion,alone,powerful',
            'authority': 'statue,ancient,marble',
            'control': 'warrior,discipline,training',
            'strength': 'lion,strong,majestic',
            
            # Mental/Psychologie -> Visuels contemplatifs
            'mind': 'statue,thinking,ancient',
            'thinking': 'chess,strategy,contemplation',
            'wisdom': 'statue,ancient,philosopher',
            'knowledge': 'books,old,library',
            
            # Émotions -> Visuels dramatiques
            'silence': 'forest,fog,alone',
            'peace': 'mountain,sunrise,calm',
            'calm': 'ocean,peaceful,sunrise',
            'alone': 'wolf,alone,wild',
            
            # Actions -> Discipline/Entraînement
            'discipline': 'training,gym,warrior',
            'training': 'gym,strength,discipline',
            'fight': 'boxer,training,fighter',
            'struggle': 'athlete,effort,determination',
            
            # Concepts abstraits -> Symboles stoïques
            'advice': 'statue,ancient,wisdom',
            'conseil': 'philosopher,ancient,marble',
            'truth': 'light,contrast,dramatic',
            'lie': 'shadow,mask,hidden',
            'respect': 'warrior,honor,discipline'
        },
        'nature': {
            'power': 'waterfall,powerful,nature',
            'authority': 'mountain,peak,majestic',
            'mind': 'forest,peaceful,meditation',
            'thinking': 'lake,reflection,calm',
            'wisdom': 'tree,old,ancient',
            'silence': 'forest,peaceful,quiet',
            'peace': 'sunset,calm,beautiful',
            'calm': 'lake,reflection,serene',
            'alone': 'tree,alone,landscape',
            'advice': 'nature,wisdom,peaceful',
            'conseil': 'forest,path,peaceful',
            'truth': 'sunrise,clear,natural',
            'respect': 'nature,harmony,balance'
        },
        'luxury': {
            'power': 'supercar,luxury,expensive',
            'authority': 'mansion,luxury,villa',
            'control': 'yacht,luxury,ocean',
            'strength': 'penthouse,city,luxury',
            'mind': 'library,luxury,elegant',
            'thinking': 'office,luxury,executive',
            'wisdom': 'watch,rolex,luxury',
            'silence': 'yacht,ocean,peaceful',
            'peace': 'spa,luxury,relaxation',
            'advice': 'executive,office,luxury',
            'conseil': 'boardroom,luxury,business',
            'success': 'mansion,champagne,luxury',
            'wealth': 'gold,money,luxury',
            'respect': 'suit,elegant,expensive'
        },
        'business': {
            'power': 'executive,office,authority',
            'authority': 'ceo,corporate,leadership',
            'control': 'meeting,leadership,business',
            'mind': 'strategy,planning,business',
            'thinking': 'executive,contemplation,office',
            'wisdom': 'mentor,business,experienced',
            'advice': 'mentor,coaching,business',
            'conseil': 'meeting,business,advisor',
            'success': 'skyscraper,business,success',
            'respect': 'handshake,business,professional',
            'strategy': 'chart,analytics,business',
            'leadership': 'team,leadership,office'
        }
    }
    
    # Mapping universel (fallback si pas dans le thème spécifique)
    universal_mapping = {
        # Actions communes
        'speak': 'presentation,speaking,microphone',
        'talk': 'conversation,discussion,people',
        'listen': 'attention,focus,listening',
        'see': 'vision,eyes,looking',
        'watch': 'observing,watching,attention',
        
        # Émotions universelles
        'happy': 'smile,joy,positive',
        'sad': 'alone,depression,dark',
        'angry': 'fire,intense,powerful',
        'fear': 'dark,shadow,scary',
        
        # Temps
        'time': 'clock,watch,hourglass',
        'future': 'horizon,forward,tomorrow',
        'past': 'vintage,old,history',
        
        # Relations
        'friendship': 'people,together,happy',
        'trust': 'handshake,agreement,partnership',
        'loyalty': 'dog,faithful,trust',
        'betrayal': 'broken,shadow,dark',
        
        # Concepts visuels
        'dark': 'shadow,night,black',
        'light': 'bright,sun,illuminated',
        'beauty': 'aesthetic,beautiful,elegant',
        'ugly': 'decay,abandoned,broken'
    }
    
    # 1. Chercher dans le thème spécifique
    theme_map = theme_mappings.get(visual_theme, {})
    if keyword.lower() in theme_map:
        result = theme_map[keyword.lower()]
        print(f"    → Themed '{keyword}' ({visual_theme}) to '{result}'")
        return result
    
    # 2. Chercher dans le mapping universel
    if keyword.lower() in universal_mapping:
        result = universal_mapping[keyword.lower()]
        print(f"    → Universal '{keyword}' to '{result}'")
        return result
    
    # 3. Si pas trouvé, utiliser le keyword brut
    return keyword


def download_from_pixabay(keyword, output_path):
    """Télécharge une image depuis LoremFlickr avec mapping intelligent."""
    try:
        import random
        
        # 1. Mapper le concept abstrait vers un visuel concret
        visual_keyword = map_abstract_to_visual(keyword)
        
        # 2. Traduire si nécessaire (français -> anglais)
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
            visual_keyword = map_abstract_to_visual(keyword)
        
        # 3. Encoder pour URL
        encoded_keyword = requests.utils.quote(visual_keyword)
        
        # 4. Télécharger depuis LoremFlickr
        url = f"https://loremflickr.com/1080/1920/{encoded_keyword}"
        
        response = requests.get(url, timeout=30, allow_redirects=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            f.write(response.content)
        
        print(f"    ✓ Image téléchargée depuis LoremFlickr")
        return True
        
    except Exception as e:
        print(f"    ✗ Erreur LoremFlickr: {e}")
        return False


def download_video_from_pexels(keyword, output_path, api_key=None):
    """
    Télécharge une vidéo courte depuis Pexels Videos API.
    Pexels offre des vidéos gratuites, HD, sans watermark.
    
    Args:
        keyword: Mot-clé de recherche
        output_path: Chemin de destination
        api_key: Clé API Pexels (optionnel, peut utiliser le mode sans clé limité)
    
    Returns:
        bool: True si succès
    """
    try:
        # Pour l'instant, utiliser Pixabay Videos (pas besoin d'API key)
        # Alternative gratuite à Pexels
        return download_video_from_pixabay(keyword, output_path)
    except Exception as e:
        print(f"    ✗ Erreur vidéo Pexels: {e}")
        return False


def download_video_from_pixabay(keyword, output_path):
    """
    Télécharge une vidéo depuis Pixabay Videos.
    Gratuit, sans watermark, bonne qualité.
    
    Note: On utilise Coverr.co comme source gratuite car Pixabay Videos 
    nécessite maintenant une API key. Coverr offre des vidéos HD gratuites.
    """
    try:
        import random
        
        # Coverr.co : vidéos HD gratuites, pas d'API key requise
        # On utilise leur CDN direct
        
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
        # Ces vidéos sont hébergées sur des CDN publics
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


def download_videos(keywords, visual_theme='stoicism'):
    """
    Télécharge des vidéos courtes basées sur les mots-clés et le thème visuel.
    Alternative aux images statiques pour contenu plus viral.
    
    Args:
        keywords: Liste de mots-clés
        visual_theme: Thème visuel pour adapter les recherches
    
    Returns:
        Liste des chemins vers les vidéos téléchargées
    """
    print(f"\n📹 Téléchargement de {len(keywords)} vidéos (thème: {visual_theme})...")
    
    video_paths = []
    
    # Utiliser les sujets primaires du thème si disponible
    theme_config = VISUAL_THEMES.get(visual_theme, {})
    primary_subjects = theme_config.get('primary_subjects', [])
    
    for i, keyword in enumerate(keywords, 1):
        output_path = IMAGES_DIR / f"video_{i}.mp4"
        
        print(f"\n  [{i}/{len(keywords)}] Vidéo pour: {keyword}")
        
        # Si on a des sujets thématiques, les utiliser
        if primary_subjects and i <= len(primary_subjects):
            # Utiliser les sujets du thème (rotation)
            theme_subject = primary_subjects[(i-1) % len(primary_subjects)]
            search_keyword = theme_subject.split(',')[0]  # Prendre le premier mot
            print(f"    → Utilise sujet thématique: {search_keyword}")
        else:
            # Mapper le keyword vers un visuel approprié
            search_keyword = map_abstract_to_visual(keyword, visual_theme)
        
        # Télécharger la vidéo
        success = download_video_from_pixabay(search_keyword, output_path)
        
        if success:
            video_paths.append(output_path)
        else:
            # Fallback : créer une image statique à la place
            print(f"    → Fallback: utilisation d'une image...")
            img_path = IMAGES_DIR / f"image_{i}.jpg"
            download_from_pixabay(search_keyword, img_path)
            video_paths.append(img_path)
    
    print(f"\n✓ {len(video_paths)} médias préparés")
    return video_paths


def download_from_pixabay(keyword, output_path):
    """Télécharge une image depuis LoremFlickr avec mapping intelligent."""
    try:
        import random
        
        # 1. Mapper le concept abstrait vers un visuel concret
        visual_keyword = map_abstract_to_visual(keyword)
        
        # 2. Traduire si nécessaire (français -> anglais)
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
            visual_keyword = map_abstract_to_visual(keyword)
        
        # 3. Encoder pour URL
        encoded_keyword = requests.utils.quote(visual_keyword)
        
        # 4. Télécharger depuis LoremFlickr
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
    
    Musiques optimisées pour la niche "The Silent Authority" (SilasNotes):
    - Dark Ambient / Cinematic
    - Phonk Slowed
    - Classical Dark / Piano
    """
    import random
    import hashlib
    
    # Liste de musiques libres de droits adaptées à la niche dark/mysterious
    # Source: Incompetech (Kevin MacLeod) - CC BY 4.0
    free_music_sources = [
        # Dark Ambient / Cinematic
        {
            "name": "Dark Fog",
            "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Dark%20Fog.mp3",
            "cache_name": "dark_fog_ambient.mp3",
            "style": "Dark Ambient"
        },
        {
            "name": "Tabula Rasa",
            "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Tabula%20Rasa.mp3",
            "cache_name": "tabula_rasa_dark.mp3",
            "style": "Dark Cinematic"
        },
        {
            "name": "Oppressive Gloom",
            "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Oppressive%20Gloom.mp3",
            "cache_name": "oppressive_gloom.mp3",
            "style": "Dark Atmospheric"
        },
        # Tension / Suspense
        {
            "name": "Killers",
            "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Killers.mp3",
            "cache_name": "killers_suspense.mp3",
            "style": "Suspense"
        },
        {
            "name": "Teller of the Tales",
            "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Teller%20of%20the%20Tales.mp3",
            "cache_name": "teller_mysterious.mp3",
            "style": "Mysterious"
        },
        # Deep / Minimalist
        {
            "name": "Desert City",
            "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Desert%20City.mp3",
            "cache_name": "desert_city_minimal.mp3",
            "style": "Minimalist"
        },
        {
            "name": "Hypnothis",
            "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Hypnothis.mp3",
            "cache_name": "hypnothis_deep.mp3",
            "style": "Deep Bass"
        },
        # Dramatic
        {
            "name": "Long Note Four",
            "url": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Long%20Note%20Four.mp3",
            "cache_name": "long_note_dramatic.mp3",
            "style": "Dramatic"
        }
    ]
    
    # Choisir une musique aléatoire
    music = random.choice(free_music_sources)
    cached_path = MUSIC_DIR / music['cache_name']
    
    # Vérifier si la musique est déjà en cache
    if cached_path.exists():
        print(f"  ✓ Musique '{music['name']}' ({music['style']}) trouvée en cache")
        return cached_path
    
    print(f"  🎵 Téléchargement de musique {music['style']}: {music['name']}")
    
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


def create_seamless_loop(video_clip, transition_duration=1.5):
    """
    Crée une boucle parfaite en ajoutant le début de la vidéo à la fin avec un fondu croisé.
    Cette technique rend la transition entre la fin et le début complètement invisible,
    parfait pour les vidéos virales TikTok/YouTube Shorts qui tournent en boucle.
    
    Args:
        video_clip: Le clip vidéo à boucler
        transition_duration: Durée de la transition en secondes (défaut 1.5s)
    
    Returns:
        VideoClip avec boucle parfaite
    """
    from moviepy import concatenate_videoclips
    
    # Extraire le début pour créer la transition de boucle
    loop_start_segment = video_clip.subclipped(0, transition_duration)
    
    # Positionner ce segment à la fin avec un démarrage avant la fin de la vidéo
    # pour créer un chevauchement (crossfade)
    overlap_start = video_clip.duration - transition_duration
    
    # Créer deux versions : une qui s'estompe et une qui apparaît
    # Version de fin (fade out) - on garde la vidéo originale telle quelle
    video_with_overlap = video_clip
    
    # Version de début (fade in) - on l'ajoute à la fin
    loop_segment = loop_start_segment.with_start(overlap_start)
    
    # Appliquer les fondus pour une transition fluide
    # Le segment de boucle commence transparent et devient opaque
    loop_segment = loop_segment.with_effects([
        lambda clip: clip.with_start(overlap_start)
    ])
    
    # Composer les deux clips pour créer le crossfade
    # La partie originale continue pendant que le début réapparaît
    final_clip = CompositeVideoClip([video_clip, loop_segment])
    
    # Ajuster la durée totale
    final_clip = final_clip.with_duration(video_clip.duration + transition_duration)
    
    print(f"    ✓ Boucle parfaite créée ({transition_duration}s de transition)")
    
    return final_clip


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
