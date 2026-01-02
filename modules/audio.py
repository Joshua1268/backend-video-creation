#!/usr/bin/env python3
"""Module de génération et traitement audio"""
import edge_tts
import whisper
import ssl
from config import AUDIO_DIR, VOICE

# Fix SSL pour macOS
ssl._create_default_https_context = ssl._create_unverified_context

async def generate_audio(text, voice=None, speed=None, pitch=None, style=None, pause_after_sentence=None):
    """Génère l'audio avec edge_tts.
    
    Args:
        text: Texte à synthétiser
        voice: Nom de la voix (ex: 'en-US-GuyNeural')
        speed: Vitesse de la voix (0.5-2.0, default=0.94)
        pitch: Hauteur de la voix (ex: '-3%', '+10%')
        style: Style de narration (neutral, narration, calm, etc.)
        pause_after_sentence: Pause en ms après les phrases (300-500ms recommandé)
    """
    from config import TTS_SPEED, TTS_PITCH, TTS_STYLE, TTS_PAUSE_AFTER_SENTENCE
    
    output_path = AUDIO_DIR / "voice.mp3"
    
    # Utiliser la voix spécifiée ou la voix par défaut
    selected_voice = voice if voice else VOICE
    
    # Paramètres par défaut
    speed = speed if speed is not None else TTS_SPEED
    pitch = pitch if pitch else TTS_PITCH
    style = style if style else TTS_STYLE
    pause_ms = pause_after_sentence if pause_after_sentence is not None else TTS_PAUSE_AFTER_SENTENCE
    
    # Convertir le pitch de % vers Hz (format requis par edge-tts)
    # edge-tts accepte seulement le format: +10Hz ou -10Hz
    # Conversion: -4% → -10Hz, +10% → +25Hz (facteur ~2.5)
    if '%' in str(pitch):
        # Extraire le nombre du pourcentage
        import re
        match = re.match(r'([+-]?\d+)%', str(pitch))
        if match:
            percent_value = int(match.group(1))
            # Conversion: multiplier par 2.5 pour avoir un effet audible
            hz_value = int(percent_value * 2.5)
            pitch_hz = f"{hz_value:+d}Hz"
            print(f"🔄 Conversion pitch: {pitch} → {pitch_hz}")
            pitch = pitch_hz
        else:
            # Fallback: pas de pitch
            pitch = "+0Hz"
            print(f"⚠️  Format pitch invalide '{pitch}', utilisation de +0Hz")
    elif 'Hz' not in str(pitch):
        # Si ni % ni Hz, ajouter Hz par défaut
        pitch = "+0Hz"
    
    # Construire le texte avec pauses SSML après les phrases
    # Détecter les fins de phrases (., !, ?) et ajouter des pauses
    import re
    print(f"📝 Texte original (longueur: {len(text)} chars)")
    
    # IMPORTANT: edge-tts ne supporte PAS les balises SSML <break> directement
    # Les pauses doivent être simulées avec des espaces ou des virgules
    # Pour l'instant, on désactive les pauses SSML car elles causent des blocages
    text_with_pauses = text  # Pas de modification SSML
    
    print(f"📝 Texte pour TTS: {text_with_pauses[:200]}...")
    
    # Calculer le rate pour edge-tts (conversion du multiplicateur en pourcentage)
    # speed=1.0 → +0%, speed=0.94 → -6%, speed=1.5 → +50%
    rate_percent = f"{(speed - 1.0) * 100:+.0f}%"
    
    print(f"🎙️  Paramètres TTS: speed={speed} ({rate_percent}), pitch={pitch}, pause={pause_ms}ms (désactivé)")
    print(f"🔊 Création Communicate: voice={selected_voice}, rate={rate_percent}, pitch={pitch}")
    
    # IMPORTANT: edge-tts ne supporte PAS le paramètre 'style' directement
    # Le style doit être intégré dans le texte SSML si supporté par la voix
    # Pour l'instant, on ignore le style car il cause des blocages
    try:
        communicate = edge_tts.Communicate(
            text_with_pauses,
            selected_voice,
            rate=rate_percent,
            pitch=pitch
        )
        
        print(f"💾 Sauvegarde audio vers: {output_path}")
        await communicate.save(str(output_path))
        print(f"✓ Audio sauvegardé!")
    except Exception as e:
        print(f"❌ ERREUR lors de la génération audio: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise
    
    print(f"✓ Audio généré avec {selected_voice} : {output_path}")
    return output_path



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
    # Auto-détection de la langue au lieu de forcer "fr"
    result = model.transcribe(str(audio_path), word_timestamps=True)
    
    print(f"✓ Audio transcrit : {len(result['segments'])} segments (langue: {result.get('language', 'auto')})")
    return result

