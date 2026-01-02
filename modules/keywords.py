#!/usr/bin/env python3
"""Extraction de mots-clés du texte"""
import re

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

