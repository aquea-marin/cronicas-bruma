#!/usr/bin/env bash
# Instalador "un click" para Linux/macOS
# Crea un entorno virtual .venv e instala dependencias opcionales.

set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "== Crónicas de Bruma - Instalador =="
if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 no está instalado." >&2
  exit 1
fi

PY=python3
$PY -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip >/dev/null

# curses en Windows se maneja en install.bat; en Linux/macOS suele venir.
# Instalamos requirements por si hay extras.
if [ -f requirements.txt ]; then
  pip install -r requirements.txt
fi

chmod +x src/rpg_unificado.py src/rpg_curses.py src/modular/main.py scripts/run.sh scripts/run-curses.sh 2>/dev/null || true

echo ""
echo "Instalación completada."
echo "Ejecuta:"
echo "  ./scripts/run.sh          # versión unificada"
echo "  ./scripts/run-curses.sh   # versión curses (inmersiva)"
