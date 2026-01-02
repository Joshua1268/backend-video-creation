# 🎙️ Guide Paramètres TTS (Text-to-Speech)

## Nouveaux Paramètres Disponibles

### 1. **Speed** (Vitesse de la voix)
- **Type**: Float (0.5 - 2.0)
- **Défaut**: `0.94`
- **Description**: Contrôle la vitesse de lecture
  - `0.5` = Très lent (dramatique)
  - `0.94` = Légèrement plus lent que normal (recommandé pour clarté)
  - `1.0` = Vitesse normale
  - `1.5` = Rapide
  - `2.0` = Très rapide

**Exemple**:
```json
{
  "tts_config": {
    "speed": 0.94
  }
}
```

---

### 2. **Pitch** (Hauteur de la voix)
- **Type**: String (pourcentage)
- **Défaut**: `"-3%"`
- **Range**: `-50%` à `+50%`
- **Description**: Ajuste la hauteur tonale
  - `-50%` = Très grave (voix profonde)
  - `-3%` = Légèrement plus grave (masculin, mystérieux)
  - `0%` = Hauteur normale
  - `+20%` = Plus aigu (énergique, jeune)
  - `+50%` = Très aigu

**Exemple**:
```json
{
  "tts_config": {
    "pitch": "-3%"
  }
}
```

---

### 3. **Style** (Style de narration)
- **Type**: String
- **Défaut**: `"neutral"`
- **Options**: Dépend de la voix choisie
  - `neutral` = Neutre (toutes voix)
  - `narration` = Style narratif (storytelling)
  - `calm` = Calme et posé
  - `cheerful` = Joyeux et énergique
  - `excited` = Excité et enthousiaste
  - `sad` = Triste
  - `angry` = En colère
  - `fearful` = Craintif

**⚠️ IMPORTANT**: Certaines voix ne supportent pas tous les styles. Si non supporté, le paramètre sera ignoré.

**Exemple**:
```json
{
  "tts_config": {
    "style": "narration"
  }
}
```

---

### 4. **Pause After Sentence** (Pauses après phrases)
- **Type**: Integer (millisecondes)
- **Défaut**: `400`
- **Range**: `0` - `2000` ms
- **Recommandé**: `300-500` ms
- **Description**: Ajoute des pauses automatiques après chaque phrase (`.`, `!`, `?`)

**Exemple**:
```json
{
  "tts_config": {
    "pause_after_sentence": 400
  }
}
```

---

## Configuration Complète (Exemple)

```json
{
  "text": "Your text here. Another sentence. Final thought.",
  "voice": "en-US-GuyNeural",
  "tts_config": {
    "speed": 0.94,
    "pitch": "-3%",
    "style": "narration",
    "pause_after_sentence": 400
  },
  "subtitle_config": {
    "font_size": 115,
    "color": "white",
    "stroke_color": "black",
    "stroke_width": 7
  },
  "video_config": {
    "num_images": 5,
    "ken_burns_zoom_speed": 0.04
  }
}
```

---

## Recommandations par Type de Contenu

### 🎭 Contenu Dramatique/Mystérieux
```json
{
  "voice": "en-US-GuyNeural",
  "tts_config": {
    "speed": 0.85,
    "pitch": "-5%",
    "style": "calm",
    "pause_after_sentence": 500
  }
}
```

### 📚 Narration d'Histoire
```json
{
  "voice": "en-GB-RyanNeural",
  "tts_config": {
    "speed": 0.94,
    "pitch": "-2%",
    "style": "narration",
    "pause_after_sentence": 400
  }
}
```

### 💪 Motivation/Inspiration
```json
{
  "voice": "en-US-DavisNeural",
  "tts_config": {
    "speed": 1.0,
    "pitch": "0%",
    "style": "cheerful",
    "pause_after_sentence": 300
  }
}
```

### 🎓 Éducatif/Informatif
```json
{
  "voice": "en-US-ChristopherNeural",
  "tts_config": {
    "speed": 0.94,
    "pitch": "-1%",
    "style": "neutral",
    "pause_after_sentence": 350
  }
}
```

---

## Voix Recommandées avec Styles

| Voix | Styles Supportés | Usage Recommandé |
|------|------------------|------------------|
| `en-US-GuyNeural` | neutral, narration, calm | Contenu dramatique, voix profonde |
| `en-US-DavisNeural` | neutral, cheerful, excited | Motivation, énergie |
| `en-GB-RyanNeural` | neutral, narration, calm, cheerful | Stories, contenu UK |
| `en-US-ChristopherNeural` | neutral, calm | Voix standard polyvalente |
| `en-US-JennyNeural` | neutral, cheerful, excited, sad | Voix féminine expressive |

---

## Test des Paramètres

Pour tester une configuration:

```bash
curl -X POST http://localhost:6000/generate \
  -H "Content-Type: application/json" \
  -d @test_tts_config.json
```

Ou via le fichier `test_tts_config.json` fourni.

---

## Notes Techniques

1. **SSML**: Les paramètres sont convertis en SSML (Speech Synthesis Markup Language) en interne
2. **Pauses**: Implémentées avec `<break time="XXXms"/>` après `.`, `!`, `?`
3. **Rate**: `speed` est converti en pourcentage pour edge-tts (`speed=0.94` → `rate=-6%`)
4. **Compatibilité**: Si un style n'est pas supporté par une voix, il sera silencieusement ignoré

---

## Valeurs par Défaut (si tts_config absent)

Si tu n'inclus pas `tts_config` dans ta requête, ces valeurs sont utilisées:
- speed: `0.94`
- pitch: `"-3%"`
- style: `"neutral"`
- pause_after_sentence: `400`
