#!/bin/bash
# Script de diagnostic Android Transfer

cd "$(dirname "$0")/.."

echo "🔍 Diagnostic de la configuration Android..."
echo ""

python3 -m modules.android_transfer
