#!/bin/bash
# Script rapide pour transférer une vidéo vers Android

cd "$(dirname "$0")"

echo "📱 Transfert vidéo vers Android..."
python3 transfer_video.py
