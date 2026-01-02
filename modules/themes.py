#!/usr/bin/env python3
"""
Système de thèmes visuels pour contenu viral TikTok/YouTube Shorts
Chaque thème définit l'esthétique complète de la vidéo
"""

VISUAL_THEMES = {
    'stoicism': {
        'name': 'Stoïcisme & Philosophie',
        'description': 'Visuels HOOK dramatiques et captivants pour contenu masculin viral',
        'style': 'dramatic,cinematic,intense,powerful',
        'primary_subjects': [
            'lion,roaring,closeup,intense,eyes',
            'storm,lightning,dramatic,powerful,dark',
            'mountain,climber,extreme,epic,danger',
            'warrior,combat,intense,action,fight',
            'wolf,eyes,closeup,intense,predator',
            'fire,explosion,dramatic,powerful,intense',
            'eagle,attack,predator,intense,closeup',
            'boxer,punch,action,intense,sweat',
            'ocean,giant,waves,storm,dramatic',
            'volcano,eruption,dramatic,powerful,fire'
        ],
        'secondary_subjects': [
            'lightning,storm,dramatic,powerful',
            'tiger,closeup,eyes,intense,predator',
            'waterfall,powerful,dramatic,epic',
            'shark,underwater,predator,intense',
            'samurai,warrior,sword,intense,dramatic'
        ],
        'colors': 'dramatic,dark,contrast,intense,bold',
        'mood': 'intense,powerful,dramatic,captivating',
        'avoid': 'boring,static,plain,generic,soft'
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
        'description': 'Visuels HOOK ultra-énergiques qui inspirent l\'action immédiate',
        'style': 'explosive,dramatic,intense,powerful,captivating',
        'primary_subjects': [
            'boxer,punch,impact,sweat,intense,action',
            'sprinter,explosive,start,muscles,intense',
            'weightlifter,extreme,strain,veins,intense',
            'climber,cliff,danger,extreme,dramatic',
            'athlete,victory,roar,emotional,intense',
            'fighter,knockout,dramatic,action,intense',
            'jump,explosive,athletic,dramatic,action',
            'training,extreme,intense,sweat,determination',
            'muscles,flexing,veins,intense,powerful',
            'champion,celebration,dramatic,victory,emotion'
        ],
        'secondary_subjects': [
            'fire,determination,burning,intense,dramatic',
            'explosion,energy,powerful,dramatic,intense',
            'lightning,power,energy,dramatic,intense'
        ],
        'colors': 'dramatic,intense,bold,powerful,energetic',
        'mood': 'explosive,intense,captivating,powerful',
        'avoid': 'boring,static,weak,soft,generic'
    },
    'dark': {
        'name': 'Dark & Mysterious',
        'description': 'Visuels HOOK sombres et captivants qui retiennent l\'attention',
        'style': 'dramatic,dark,intense,mysterious,captivating',
        'primary_subjects': [
            'wolf,eyes,glowing,closeup,intense,predator',
            'lightning,storm,night,dramatic,powerful',
            'moon,blood,red,dramatic,ominous',
            'forest,fog,mysterious,eerie,dramatic',
            'owl,eyes,closeup,intense,predator,night',
            'snake,eyes,closeup,dangerous,intense',
            'panther,eyes,glowing,dark,predator,intense',
            'raven,closeup,dramatic,mysterious,dark',
            'cave,glowing,mysterious,dramatic,crystals',
            'waterfall,night,moonlight,dramatic,mysterious'
        ],
        'secondary_subjects': [
            'spider,web,droplets,closeup,dramatic',
            'bat,flying,night,dramatic,silhouette',
            'scorpion,closeup,dangerous,dramatic,intense'
        ],
        'colors': 'dramatic,dark,contrast,intense,mysterious',
        'mood': 'captivating,intense,mysterious,dramatic',
        'avoid': 'boring,generic,plain,bright,soft,static'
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


def map_abstract_to_visual(keyword, visual_theme='stoicism'):
    """
    Mappe les concepts abstraits vers des visuels concrets SELON LE THÈME.
    Permet d'adapter les visuels au style de contenu viral TikTok.
    
    Args:
        keyword: Le mot-clé à convertir
        visual_theme: Le thème visuel à appliquer
    
    Returns:
        String de keywords visuels optimisés pour le thème
    """
    
    # Mapping thématique : concept -> visuels par thème
    theme_mappings = {
        'stoicism': {
            'power': 'lion,alone,powerful',
            'authority': 'statue,ancient,marble',
            'control': 'warrior,discipline,training',
            'strength': 'lion,strong,majestic',
            'mind': 'statue,thinking,ancient',
            'thinking': 'chess,strategy,contemplation',
            'wisdom': 'statue,ancient,philosopher',
            'knowledge': 'books,old,library',
            'silence': 'forest,fog,alone',
            'peace': 'mountain,sunrise,calm',
            'calm': 'ocean,peaceful,sunrise',
            'alone': 'wolf,alone,wild',
            'discipline': 'training,gym,warrior',
            'training': 'gym,strength,discipline',
            'fight': 'boxer,training,fighter',
            'struggle': 'athlete,effort,determination',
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
    
    # Mapping universel (fallback)
    universal_mapping = {
        'speak': 'presentation,speaking,microphone',
        'talk': 'conversation,discussion,people',
        'listen': 'attention,focus,listening',
        'see': 'vision,eyes,looking',
        'watch': 'observing,watching,attention',
        'happy': 'smile,joy,positive',
        'sad': 'alone,depression,dark',
        'angry': 'fire,intense,powerful',
        'fear': 'dark,shadow,scary',
        'time': 'clock,watch,hourglass',
        'future': 'horizon,forward,tomorrow',
        'past': 'vintage,old,history',
        'friendship': 'people,together,happy',
        'trust': 'handshake,agreement,partnership',
        'loyalty': 'dog,faithful,trust',
        'betrayal': 'broken,shadow,dark',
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
    
    # 3. Retourner le keyword brut
    return keyword
