#!/usr/bin/env python3
"""Gestion de la musique de fond"""
import requests
import hashlib
from pathlib import Path
from config import MUSIC_DIR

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


def download_background_music(url, output_path):
    """
    Télécharge une musique depuis une URL et la sauvegarde.
    Retourne True si succès, False sinon.
    """
    try:
        print(f"  ⏬ Téléchargement depuis: {url[:60]}...")
        
        # Télécharger avec timeout et streaming
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        # Créer le dossier si nécessaire
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Sauvegarder le fichier
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        progress = (downloaded / total_size) * 100
                        print(f"  📊 Progression: {progress:.1f}%", end='\r')
        
        print(f"\n  ✓ Musique téléchargée: {output_path.name} ({downloaded / 1024 / 1024:.2f} MB)")
        return True
        
    except requests.exceptions.Timeout:
        print(f"  ❌ Timeout lors du téléchargement de la musique (>30s)")
        return False
    except requests.exceptions.RequestException as e:
        print(f"  ❌ Erreur de téléchargement: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Erreur inattendue: {e}")
        return False

