#!/usr/bin/env bash
# install-tools.sh - Instala herramientas CLI modernas para productividad
# Compatible con Pop!_OS 22.04 / Ubuntu 22.04 (apt). Revisar antes de ejecutar.

set -euo pipefail

if [[ $EUID -eq 0 ]]; then
  echo "No ejecutes este script como root; usará sudo cuando haga falta."
  exit 1
fi

log() { printf '\033[1;32m[+]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[!]\033[0m %s\n' "$*"; }

log "Actualizando índices apt..."
sudo apt update

log "Instalando herramientas desde apt (disponibles en Ubuntu/Pop!_OS)..."
sudo apt install -y \
  fzf \
  ripgrep \
  bat \
  fd-find \
  curl \
  git \
  xclip \
  unzip \
  htop

# bat en Ubuntu se instala como batcat
if command -v batcat >/dev/null 2>&1 && ! command -v bat >/dev/null 2>&1; then
  mkdir -p ~/.local/bin
  ln -sf "$(command -v batcat)" ~/.local/bin/bat
  log "Symlink bat -> batcat creado en ~/.local/bin/bat"
fi

# fd en Ubuntu se instala como fdfind
if command -v fdfind >/dev/null 2>&1 && ! command -v fd >/dev/null 2>&1; then
  mkdir -p ~/.local/bin
  ln -sf "$(command -v fdfind)" ~/.local/bin/fd
  log "Symlink fd -> fdfind creado en ~/.local/bin/fd"
fi

# eza (no siempre en repos default de 22.04) - instalar desde repo oficial si se desea
if ! command -v eza >/dev/null 2>&1; then
  warn "eza no instalado. Opcional: instalar desde https://github.com/eza-community/eza"
  warn "  sudo mkdir -p /etc/apt/keyrings"
  warn "  wget -qO- https://raw.githubusercontent.com/eza-community/eza/main/deb.asc | sudo gpg --dearmor -o /etc/apt/keyrings/gierens.gpg"
  warn "  echo 'deb [signed-by=/etc/apt/keyrings/gierens.gpg] http://deb.gierens.de stable main' | sudo tee /etc/apt/sources.list.d/gierens.list"
  warn "  sudo apt update && sudo apt install -y eza"
fi

# zoxide
if ! command -v zoxide >/dev/null 2>&1; then
  log "Instalando zoxide..."
  curl -sSfL https://raw.githubusercontent.com/ajeetdsouza/zoxide/main/install.sh | sh
else
  log "zoxide ya instalado"
fi

# starship
if ! command -v starship >/dev/null 2>&1; then
  log "Instalando starship..."
  curl -sS https://starship.rs/install.sh | sh -s -- -y
else
  log "starship ya instalado"
fi

echo ""
log "Instalación finalizada. Abre una nueva terminal o ejecuta: source ~/.bashrc"
log "Herramientas: fzf rg bat fd zoxide starship (según disponibilidad)"
