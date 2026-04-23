#!/bin/bash
# Script pour configurer Android Transfer

cd "$(dirname "$0")/.."

echo "🤖 Assistant de configuration Android"
echo ""

python3 scripts/setup_android.py
