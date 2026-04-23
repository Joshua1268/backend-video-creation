#!/usr/bin/env python3
"""
Exemple d'utilisation de l'API avec transfert Android automatique
"""
import requests
import time
import sys

API_URL = "http://localhost:6000"


def check_api_status():
    """Vérifie que l'API est accessible."""
    try:
        response = requests.get(f"{API_URL}/")
        data = response.json()
        print(f"✅ API {data['name']} v{data['version']}")
        
        android_config = data.get('android', {})
        if android_config.get('enabled'):
            print(f"📱 Android Transfer: Activé")
            print(f"   Émulateur: {android_config.get('emulator')}")
            print(f"   Destination: {android_config.get('destination')}")
        else:
            print("⚠️  Android Transfer: Désactivé")
        
        return True
    except Exception as e:
        print(f"❌ API inaccessible: {e}")
        print("💡 Lancez l'API avec: uvicorn api:app --reload --port 6000")
        return False


def generate_video(text, theme="stoicism", use_videos=False, android_transfer=None):
    """
    Génère une vidéo via l'API.
    
    Args:
        text: Texte de narration
        theme: Thème visuel
        use_videos: Utiliser des vidéos au lieu d'images
        android_transfer: True/False/None (None = utiliser config .env)
    
    Returns:
        (job_id, video_url) ou (None, None) si erreur
    """
    payload = {
        "text": text,
        "video_config": {
            "visual_theme": theme,
            "use_videos": use_videos
        }
    }
    
    # Ajouter android_transfer si spécifié
    if android_transfer is not None:
        payload["video_config"]["android_transfer"] = android_transfer
    
    print(f"\n📹 Génération de vidéo...")
    print(f"   Texte: {text[:50]}{'...' if len(text) > 50 else ''}")
    print(f"   Thème: {theme}")
    print(f"   Type: {'Vidéos' if use_videos else 'Images'}")
    
    try:
        response = requests.post(f"{API_URL}/generate", json=payload)
        response.raise_for_status()
        job_data = response.json()
        job_id = job_data["job_id"]
        
        print(f"✅ Job créé: {job_id}")
        return job_id, None
    
    except Exception as e:
        print(f"❌ Erreur lors de la création du job: {e}")
        return None, None


def wait_for_completion(job_id, check_interval=3):
    """
    Attend la fin du job et affiche la progression.
    
    Args:
        job_id: ID du job
        check_interval: Intervalle de vérification en secondes
    
    Returns:
        True si succès, False si erreur
    """
    print(f"\n⏳ Traitement en cours...")
    
    last_progress = 0
    
    while True:
        try:
            response = requests.get(f"{API_URL}/status/{job_id}")
            response.raise_for_status()
            status_data = response.json()
            
            status = status_data["status"]
            progress = status_data["progress"]
            message = status_data["message"]
            
            # Afficher seulement si changement
            if progress != last_progress:
                bar_length = 30
                filled = int(bar_length * progress / 100)
                bar = "█" * filled + "░" * (bar_length - filled)
                print(f"   [{bar}] {progress}% - {message}")
                last_progress = progress
            
            if status == "completed":
                print(f"\n✅ {message}")
                video_url = status_data.get("video_url")
                return True, video_url
            
            elif status == "failed":
                error = status_data.get("error", "Erreur inconnue")
                print(f"\n❌ Échec: {error}")
                return False, None
            
            time.sleep(check_interval)
        
        except Exception as e:
            print(f"\n❌ Erreur lors de la vérification: {e}")
            return False, None


def download_video(job_id, output_path=None):
    """
    Télécharge la vidéo générée.
    
    Args:
        job_id: ID du job
        output_path: Chemin de destination (optionnel)
    
    Returns:
        Chemin du fichier téléchargé ou None
    """
    if output_path is None:
        output_path = f"video_{job_id}.mp4"
    
    try:
        print(f"\n💾 Téléchargement de la vidéo...")
        response = requests.get(f"{API_URL}/video/{job_id}", stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✅ Vidéo téléchargée: {output_path}")
        return output_path
    
    except Exception as e:
        print(f"❌ Erreur lors du téléchargement: {e}")
        return None


def main():
    """Exemple d'utilisation."""
    print("=" * 60)
    print("🎬 GÉNÉRATEUR DE VIDÉOS - API avec Android Transfer")
    print("=" * 60)
    
    # Vérifier l'API
    if not check_api_status():
        return
    
    print("\n" + "-" * 60)
    
    # Exemple 1: Génération simple (config .env)
    print("\n📝 Exemple 1: Génération avec config par défaut")
    text = "Silence is the most powerful force in the universe. When others speak, the wise listen."
    
    job_id, _ = generate_video(text, theme="stoicism")
    
    if job_id:
        success, video_url = wait_for_completion(job_id)
        
        if success:
            print(f"\n🎉 Succès!")
            print(f"   Job ID: {job_id}")
            print(f"   URL: {API_URL}{video_url}")
            
            # Télécharger localement (optionnel)
            download = input("\n💾 Télécharger la vidéo localement? (o/n): ").strip().lower()
            if download == 'o':
                download_video(job_id)
    
    # Exemple 2: Batch avec transfert Android forcé
    print("\n" + "-" * 60)
    batch = input("\n🔄 Générer un batch de 3 vidéos? (o/n): ").strip().lower()
    
    if batch == 'o':
        texts = [
            "Discipline equals freedom",
            "The obstacle is the way",
            "Embrace the challenge"
        ]
        
        print(f"\n📋 Génération de {len(texts)} vidéos...")
        
        jobs = []
        for i, text in enumerate(texts, 1):
            print(f"\n{i}/{len(texts)}: {text}")
            job_id, _ = generate_video(
                text,
                theme="stoicism",
                android_transfer=True  # Forcer le transfert
            )
            if job_id:
                jobs.append(job_id)
        
        # Attendre tous les jobs
        print(f"\n⏳ Traitement de {len(jobs)} jobs...")
        
        for i, job_id in enumerate(jobs, 1):
            print(f"\n--- Job {i}/{len(jobs)} ({job_id}) ---")
            success, video_url = wait_for_completion(job_id, check_interval=2)
            
            if success:
                print(f"✅ Job {i} terminé!")
        
        print(f"\n🎉 Batch terminé! {len(jobs)} vidéos générées et transférées!")
    
    print("\n" + "=" * 60)
    print("✨ Terminé!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interruption utilisateur")
        sys.exit(0)
