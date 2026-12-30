#!/usr/bin/env bash
# Fallout 4 - dublagem PT-BR: desinstalador para Linux. Uso: bash desinstalar.sh [--jogo "<pasta do jogo>"]
exec bash "$(cd "$(dirname "$0")" && pwd)/instalar.sh" --desinstalar "$@"
