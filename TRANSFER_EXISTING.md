# 📱 Transférer des Vidéos Existantes

## 🚀 Utilisation Rapide

### Méthode 1 : Script Python (Recommandé)

```bash
python3 transfer_video.py
```

**Interface interactive :**
- Affiche toutes les vidéos dans `output/`
- Sélectionnez par numéro (1, 2, 3...)
- Ou tapez `a` pour transférer toutes les vidéos
- Transfert automatique vers l'émulateur connecté

### Méthode 2 : Script Shell

```bash
./push_to_android.sh
```

Plus court mais identique à la méthode 1.

### Méthode 3 : Ligne de Commande Directe

```bash
# Transférer une vidéo spécifique
adb push output/video_abc123.mp4 /sdcard/DCIM/ContentAuto/

# Scanner le média pour la galerie
adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE \
  -d file:///sdcard/DCIM/ContentAuto/video_abc123.mp4
```

---

## 📋 Exemples

### Transférer une seule vidéo

```bash
$ python3 transfer_video.py

📹 Vidéos disponibles (3):
  1. video_123.mp4 (14 MB)
  2. video_456.mp4 (32 MB)
  3. video_789.mp4 (18 MB)

🔢 Choisir une vidéo: 2

📤 Transfert de video_456.mp4...
✅ Vidéo transférée avec succès!
```

### Transférer toutes les vidéos

```bash
$ python3 transfer_video.py

📹 Vidéos disponibles (3):
  1. video_123.mp4 (14 MB)
  2. video_456.mp4 (32 MB)
  3. video_789.mp4 (18 MB)

🔢 Choisir une vidéo: a

📤 Transfert de 3 vidéos...
[1/3] video_123.mp4 ✅
[2/3] video_456.mp4 ✅
[3/3] video_789.mp4 ✅

✅ 3/3 vidéos transférées!
```

---

## 🔧 Dépannage

### Problème : "Aucune vidéo trouvée"

```bash
# Vérifier le contenu du dossier output/
ls -lh output/*.mp4

# Si vide, générer une vidéo
python3 main.py
```

### Problème : "Aucun appareil connecté"

```bash
# Vérifier les émulateurs
adb devices

# Si vide, démarrer l'émulateur
# Via Android Studio ou terminal
```

### Problème : Transfert échoue

```bash
# Diagnostic complet
python3 -m modules.android_transfer

# Redémarrer ADB
adb kill-server
adb start-server
```

---

## 📍 Où Trouver les Vidéos sur Android

**Emplacements :**
- `/sdcard/DCIM/ContentAuto/` (par défaut)
- Visible dans **Galerie**
- Visible dans **Google Photos**

**Vérifier depuis le terminal :**
```bash
# Lister les vidéos transférées
adb shell ls -la /sdcard/DCIM/ContentAuto/

# Ouvrir la galerie sur l'émulateur
adb shell am start -a android.intent.action.VIEW -t video/*
```

---

## 💡 Cas d'Usage

### Transférer après génération manuelle

```bash
# 1. Générer la vidéo (sans transfert auto)
python3 main.py

# 2. Vérifier le résultat
open output/final_video.mp4

# 3. Si OK, transférer
python3 transfer_video.py
```

### Batch de vidéos déjà créées

```bash
# Plusieurs vidéos dans output/
# Transférer toutes en une fois
python3 transfer_video.py
# Tapez 'a'
```

### Re-transférer après erreur

```bash
# Si le transfert auto a échoué pendant main.py
# Re-transférer manuellement
python3 transfer_video.py
```

---

## 🎯 Workflow Complet

```bash
# Option A : Transfert automatique (recommandé)
python3 main.py  # Génère + transfère automatiquement

# Option B : Transfert manuel
python3 main.py  # avec ANDROID_AUTO_TRANSFER=false
python3 transfer_video.py  # Transférer après validation
```

---

## 📊 Commandes Utiles

```bash
# Voir les vidéos locales
ls -lh output/*.mp4

# Voir les vidéos sur Android
adb shell ls -la /sdcard/DCIM/ContentAuto/

# Espace disponible sur Android
adb shell df -h /sdcard

# Supprimer une vidéo de Android
adb shell rm /sdcard/DCIM/ContentAuto/video_123.mp4

# Récupérer une vidéo depuis Android
adb pull /sdcard/DCIM/ContentAuto/video_123.mp4 ./backup/
```

---

**✨ Simple et efficace!**
