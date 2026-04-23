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
    print(f"📝 Texte pour TTS: {text[:200]}...")
    
    # Calculer le rate pour edge-tts (conversion du multiplicateur en pourcentage)
    # speed=1.0 → +0%, speed=0.94 → -6%, speed=1.5 → +50%
    rate_percent = f"{(speed - 1.0) * 100:+.0f}%"
    
    print(f"🎙️  Paramètres TTS: speed={speed} ({rate_percent}), pitch={pitch}, pause={pause_ms}ms")
    print(f"🔊 Création Communicate: voice={selected_voice}, rate={rate_percent}, pitch={pitch}")
    
    # IMPORTANT: edge-tts ne supporte PAS le paramètre 'style' directement
    # Le style doit être intégré dans le texte SSML si supporté par la voix
    # Pour l'instant, on ignore le style car il cause des blocages
    try:
        communicate = edge_tts.Communicate(
            text,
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
    
    # Réduire les pauses trop longues entre les phrases
    output_path = reduce_long_pauses(output_path)
    
    # Post-traitement: améliorer les basses et réduire le son métallique
    output_path = enhance_voice_bass(output_path)
    
    return output_path


def reduce_long_pauses(audio_path):
    """
    Réduit les pauses silencieuses trop longues entre les phrases.
    Garde la vitesse de la voix intacte, ne modifie que les silences.
    """
    import subprocess
    from pathlib import Path
    
    print("  ⚡ Réduction des pauses longues entre phrases...")
    
    temp_path = audio_path.parent / f"{audio_path.stem}_shortened{audio_path.suffix}"
    
    try:
        # Utiliser silenceremove pour réduire les silences trop longs
        # stop_threshold: niveau de silence (-50dB = très silencieux)
        # stop_duration: durée minimale d'un silence à détecter (0.5s)
        # stop_silence: garder seulement 0.3s de silence au lieu de tout
        cmd = [
            'ffmpeg', '-i', str(audio_path),
            '-af',
            'silenceremove='
            'start_periods=1:'           # Nettoyer silence au début
            'start_threshold=-50dB:'     # Seuil de détection
            'start_silence=0.1:'         # Garder 0.1s au début
            'stop_periods=-1:'           # Traiter tous les silences
            'stop_threshold=-50dB:'      # Même seuil
            'stop_duration=0.4:'         # Détecter silences > 0.4s
            'stop_silence=0.25',         # Les réduire à 0.25s
            '-c:a', 'libmp3lame', '-q:a', '2',
            '-y', str(temp_path)
        ]
        
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=60
        )
        
        if result.returncode == 0 and temp_path.exists():
            import shutil
            shutil.move(str(temp_path), str(audio_path))
            print(f"  ✓ Silences longs raccourcis (>0.4s → 0.25s)")
            return audio_path
        else:
            if temp_path.exists():
                temp_path.unlink()
            print(f"  ⚠️  Réduction des silences non appliquée")
            return audio_path
            
    except Exception as e:
        print(f"  ⚠️  Erreur lors de la réduction des silences: {e}")
        if temp_path.exists():
            temp_path.unlink()
        return audio_path


def enhance_voice_bass(audio_path):
    """
    Améliore la voix en ajoutant des basses arrondies et en réduisant les fréquences métalliques.
    
    Applique un égaliseur avec:
    - Boost des basses (80-200 Hz) : +6dB pour chaleur
    - Réduction des hautes métalliques (4-8 kHz) : -4dB pour adoucir
    - Légère compression pour uniformiser
    """
    import subprocess
    from pathlib import Path
    
    print("  🎚️  Application de l'égaliseur (basses arrondies)...")
    
    temp_path = audio_path.parent / f"{audio_path.stem}_enhanced{audio_path.suffix}"
    
    try:
        # Commande ffmpeg avec égaliseur multi-bandes
        # equalizer=f=FREQ:t=TYPE:w=WIDTH:g=GAIN
        # TYPE: q (Q-factor based), o (octave), h (Hz bandwidth), s (slope)
        cmd = [
            'ffmpeg', '-i', str(audio_path),
            '-af',
            # Égaliseur multi-bandes pour voix masculine chaleureuse
            'equalizer=f=100:t=q:w=2:g=6,'     # Boost basses profondes (+6dB à 100Hz, large)
            'equalizer=f=200:t=q:w=1.5:g=4,'   # Boost bas-médiums (+4dB à 200Hz)
            'equalizer=f=500:t=q:w=1:g=2,'     # Légère chaleur médiums (+2dB à 500Hz)
            'equalizer=f=3000:t=q:w=2:g=-2,'   # Réduction nasalité (-2dB à 3kHz)
            'equalizer=f=6000:t=q:w=2:g=-4,'   # Réduction métallique (-4dB à 6kHz)
            'equalizer=f=10000:t=q:w=2:g=-3',  # Réduction sibilance (-3dB à 10kHz)
            '-c:a', 'libmp3lame', '-q:a', '2',  # MP3 haute qualité
            '-y', str(temp_path)
        ]
        
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=60
        )
        
        if result.returncode == 0 and temp_path.exists():
            # Remplacer le fichier original par la version améliorée
            import shutil
            shutil.move(str(temp_path), str(audio_path))
            print(f"  ✓ Égaliseur appliqué: basses +6dB, aigus métalliques -4dB")
            return audio_path
        else:
            error = result.stderr.decode() if result.stderr else "Erreur inconnue"
            print(f"  ⚠️  Échec de l'égaliseur: {error[:200]}")
            if temp_path.exists():
                temp_path.unlink()
            return audio_path
            
    except subprocess.TimeoutExpired:
        print(f"  ⚠️  Timeout lors de l'égaliseur (>60s)")
        if temp_path.exists():
            temp_path.unlink()
        return audio_path
    except Exception as e:
        print(f"  ⚠️  Erreur lors de l'égaliseur: {e}")
        if temp_path.exists():
            temp_path.unlink()
        return audio_path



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

