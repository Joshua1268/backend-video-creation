# 📱 Guide Rapide - Transfert Android

## 🚀 Démarrage Rapide (3 étapes)

### 1. Vérifier votre configuration

```bash
# Lancer le diagnostic
python3 -m modules.android_transfer
```

Vous devriez voir:
- ✅ ADB trouvé
- ✅ Émulateurs disponibles
- ✅ Appareils connectés (si émulateur démarré)

### 2. Démarrer votre émulateur

**Option A: Depuis Android Studio**
- Ouvrir Android Studio
- AVD Manager → Lancer Pixel 7

**Option B: Depuis le terminal**
```bash
~/Library/Android/sdk/emulator/emulator -avd Pixel_7_API_34 &
```

**Vérifier que l'émulateur est connecté:**
```bash
adb devices
# Devrait afficher: emulator-5554   device
```

### 3. Générer une vidéo

```bash
# La vidéo sera automatiquement transférée vers l'émulateur
python3 main.py
```

## 📋 Commandes Utiles

```bash
# Diagnostic complet
python3 -m modules.android_transfer

# Assistant interactif
python3 scripts/setup_android.py

# Vérifier les appareils connectés
adb devices

# Lister fichiers transférés sur Android
adb shell ls -la /sdcard/DCIM/ContentAuto/

# Transférer manuellement une vidéo
adb push output/final_video.mp4 /sdcard/DCIM/

# Ouvrir la galerie sur l'émulateur
adb shell am start -a android.intent.action.VIEW -t image/*
```

## ⚙️ Configuration (.env)

```env
# Activer/désactiver le transfert automatique
ANDROID_AUTO_TRANSFER=true

# Nom de votre émulateur (vérifier avec le diagnostic)
ANDROID_EMULATOR_NAME=Pixel_7_API_34

# Dossier de destination
ANDROID_DESTINATION=/sdcard/DCIM/ContentAuto/

# Démarrage auto de l'émulateur (optionnel, lent)
ANDROID_AUTO_START_EMULATOR=false
```

## 🔧 Problèmes Courants

### ADB non trouvé
```bash
# Ajouter au PATH
echo 'export PATH="$HOME/Library/Android/sdk/platform-tools:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### Émulateur non détecté
```bash
# 1. Vérifier qu'il est démarré
adb devices

# 2. Si vide, redémarrer l'émulateur
# 3. Attendre 1-2 minutes pour le boot complet
```

### Mauvais nom d'émulateur
```bash
# Lister les noms exacts
~/Library/Android/sdk/emulator/emulator -list-avds

# Copier le nom exact dans .env
```

## 🎯 Workflow Quotidien

```bash
# Matin: Démarrer l'émulateur
# (Garder ouvert toute la journée)

# Générer des vidéos
python3 main.py

# Les vidéos s'accumulent automatiquement dans l'émulateur
# Ouvrir la galerie pour poster
```

## 📍 Où Trouver les Vidéos sur Android

- **Galerie** → Album "DCIM"
- **Google Photos** → Dossier "ContentAuto"
- Chemin: `/sdcard/DCIM/ContentAuto/`

---

**Documentation complète:** [ANDROID_SETUP.md](ANDROID_SETUP.md)
