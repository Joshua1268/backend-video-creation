# 📱 Guide de Configuration Android Transfer

## 🎯 Objectif

Transférer automatiquement les vidéos créées vers votre émulateur Android Pixel 7 après chaque génération.

## ✅ Prérequis

1. **Android Studio installé** avec SDK Platform Tools
2. **Émulateur Pixel 7 créé** dans Android Studio
3. **ADB accessible** (Android Debug Bridge)

## 🚀 Installation Rapide

### 1. Vérifier que ADB est accessible

```bash
# Vérifier si adb est dans le PATH
which adb

# Si adb n'est pas trouvé, ajoutez-le au PATH:
# Ajoutez dans ~/.zshrc ou ~/.bash_profile:
export PATH="$HOME/Library/Android/sdk/platform-tools:$PATH"

# Puis rechargez:
source ~/.zshrc
```

### 2. Lister vos émulateurs disponibles

```bash
# Méthode 1: Script d'assistance
python scripts/setup_android.py

# Méthode 2: Directement
python -m modules.android_transfer
```

### 3. Configurer le fichier .env

```bash
# Copier l'exemple
cp .env.example .env

# Éditer avec vos paramètres
nano .env
```

Exemple de configuration `.env`:

```env
# API Keys
PEXELS_API_KEY=votre_clé_ici

# Android Transfer - ACTIVÉ
ANDROID_AUTO_TRANSFER=true

# Nom de votre émulateur (vérifiez avec le script)
ANDROID_EMULATOR_NAME=Pixel_7_API_34

# Dossier sur Android
ANDROID_DESTINATION=/sdcard/DCIM/ContentAuto/

# Démarrage auto (optionnel, peut être lent)
ANDROID_AUTO_START_EMULATOR=false
```

### 4. Tester la configuration

```bash
# Diagnostic complet
python -m modules.android_transfer

# Ou avec l'assistant interactif
python scripts/setup_android.py
```

## 📋 Workflow Complet

### Option 1: Transfert automatique (recommandé)

1. **Démarrer l'émulateur manuellement** dans Android Studio
2. **Lancer la génération de vidéo**:
   ```bash
   python main.py
   ```
3. **La vidéo est automatiquement transférée** vers l'émulateur
4. **Ouvrir la galerie** sur l'émulateur pour poster

### Option 2: Transfert manuel

Si vous préférez contrôler quand transférer:

1. Désactiver le transfert auto dans `.env`:
   ```env
   ANDROID_AUTO_TRANSFER=false
   ```

2. Générer la vidéo:
   ```bash
   python main.py
   ```

3. Transférer manuellement:
   ```bash
   python scripts/setup_android.py
   # Choisir l'option 5 (Tester le transfert)
   ```

### Option 3: Démarrage automatique de l'émulateur

Si vous voulez que l'émulateur démarre automatiquement:

1. Activer dans `.env`:
   ```env
   ANDROID_AUTO_START_EMULATOR=true
   ```

2. **Note**: Le démarrage prend 1-2 minutes

## 🔧 Dépannage

### Problème: ADB non trouvé

**Solution**:
```bash
# Trouver le chemin de votre SDK
ls ~/Library/Android/sdk/platform-tools/adb

# Ajouter au PATH dans ~/.zshrc
echo 'export PATH="$HOME/Library/Android/sdk/platform-tools:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### Problème: Émulateur non détecté

**Solution**:
```bash
# Vérifier que l'émulateur est démarré
adb devices

# Devrait afficher:
# List of devices attached
# emulator-5554   device
```

Si vide, démarrez l'émulateur dans Android Studio.

### Problème: Mauvais nom d'émulateur

**Solution**:
```bash
# Lister vos émulateurs
~/Library/Android/sdk/emulator/emulator -list-avds

# Copier le nom exact dans .env
ANDROID_EMULATOR_NAME=Nom_Exact_Ici
```

### Problème: Transfert échoue

**Solutions**:
1. Vérifier que l'émulateur est bien démarré et en état "device":
   ```bash
   adb devices
   ```

2. Tester un transfert manuel simple:
   ```bash
   adb push output/final_video.mp4 /sdcard/DCIM/
   ```

3. Vérifier les permissions (normalement OK sur émulateur):
   ```bash
   adb shell ls -la /sdcard/DCIM/
   ```

## 📱 Emplacements sur Android

Les vidéos sont transférées dans:
- `/sdcard/DCIM/ContentAuto/` (par défaut)
- Accessible depuis la **Galerie** ou **Google Photos**
- Dossier **DCIM** = Digital Camera Images (standard Android)

Pour changer l'emplacement, modifier dans `.env`:
```env
ANDROID_DESTINATION=/sdcard/Movies/MyVideos/
```

## 🎬 Utilisation Quotidienne

### Workflow optimal:

1. **Matin**: Démarrer l'émulateur Pixel 7 dans Android Studio
2. **Tout au long de la journée**: 
   ```bash
   python main.py
   ```
   Les vidéos s'accumulent automatiquement dans l'émulateur
3. **Poster**: Ouvrir la galerie, sélectionner, poster sur TikTok/Instagram

### Tips:

- **Garder l'émulateur ouvert** toute la journée pour transferts instantanés
- **Créer plusieurs vidéos**: Elles s'accumulent dans le dossier
- **Organiser**: Les vidéos ont des timestamps dans leurs noms

## 🧪 Commandes Utiles

```bash
# Diagnostic complet
python -m modules.android_transfer

# Assistant interactif
python scripts/setup_android.py

# Lister émulateurs
~/Library/Android/sdk/emulator/emulator -list-avds

# Démarrer émulateur (terminal)
~/Library/Android/sdk/emulator/emulator -avd Pixel_7_API_34

# Lister appareils connectés
adb devices

# Transférer manuellement
adb push output/final_video.mp4 /sdcard/DCIM/

# Lister fichiers sur Android
adb shell ls -la /sdcard/DCIM/ContentAuto/

# Ouvrir galerie Android
adb shell am start -a android.intent.action.VIEW -t image/* -d file:///sdcard/DCIM/
```

## 🎯 Exemple Complet

```bash
# 1. Configuration initiale (une seule fois)
python scripts/setup_android.py  # Choisir option 6
nano .env  # Configurer

# 2. Démarrer émulateur (dans Android Studio ou terminal)
~/Library/Android/sdk/emulator/emulator -avd Pixel_7_API_34 &

# 3. Attendre 1-2 minutes, vérifier
adb devices

# 4. Générer et transférer automatiquement
python main.py

# 5. Vérifier sur Android
adb shell ls -la /sdcard/DCIM/ContentAuto/
```

## 📞 Support

Si problème persistant:
1. Lancer: `python -m modules.android_transfer`
2. Noter les messages d'erreur
3. Vérifier que Android Studio SDK est à jour
4. Redémarrer l'émulateur

---

**Prêt à automatiser!** 🚀
