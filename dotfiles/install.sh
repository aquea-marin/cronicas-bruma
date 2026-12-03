#!/usr/bin/env bash
# install.sh - Instalador seguro de dotfiles (Pop!_OS/Ubuntu)
# Hace backup de archivos existentes antes de crear symlinks.

set -euo pipefail

DOTFILES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="$HOME/.dotfiles_backup_$(date +%Y%m%d_%H%M%S)"
DRY_RUN=false

for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=true ;;
    -h|--help)
      echo "Uso: ./install.sh [--dry-run]"
      echo "  --dry-run  Muestra lo que haría sin modificar nada"
      exit 0
      ;;
  esac
done

log() { printf '\033[1;32m[+]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[!]\033[0m %s\n' "$*"; }
doit() {
  if $DRY_RUN; then echo "  DRY-RUN: $*"; else eval "$@"; fi
}

backup_if_exists() {
  local target="$1"
  if [ -e "$target" ] || [ -L "$target" ]; then
    if [ ! -d "$BACKUP_DIR" ]; then
      doit "mkdir -p '$BACKUP_DIR'"
      log "Backup en: $BACKUP_DIR"
    fi
    doit "mv '$target' '$BACKUP_DIR/'"
    warn "Backup: $target"
  fi
}

link_file() {
  local src="$1" dst="$2"
  if [ -L "$dst" ] && [ "$(readlink -f "$dst")" = "$(readlink -f "$src")" ]; then
    log "Ya enlazado: $dst"
    return
  fi
  backup_if_exists "$dst"
  doit "mkdir -p \"$(dirname "$dst")\""
  doit "ln -s '$src' '$dst'"
  log "Enlazado: $dst -> $src"
}

echo "== Dotfiles installer =="
echo "Fuente: $DOTFILES_DIR"
$DRY_RUN && warn "Modo dry-run: no se harán cambios"

link_file "$DOTFILES_DIR/.bashrc" "$HOME/.bashrc"
link_file "$DOTFILES_DIR/.bash_aliases" "$HOME/.bash_aliases"
link_file "$DOTFILES_DIR/.inputrc" "$HOME/.inputrc"

# gitconfig: copiar en vez de symlink para que el usuario ponga su nombre/email
if [ ! -f "$HOME/.gitconfig" ]; then
  doit "cp '$DOTFILES_DIR/.gitconfig' '$HOME/.gitconfig'"
  warn "Copiado .gitconfig - edita tu nombre y email: git config --global user.name 'Tu Nombre'"
else
  warn "~/.gitconfig ya existe, no se sobreescribe. Revisa $DOTFILES_DIR/.gitconfig para alias sugeridos."
fi

# starship config
if [ -f "$DOTFILES_DIR/.config/starship.toml" ]; then
  link_file "$DOTFILES_DIR/.config/starship.toml" "$HOME/.config/starship.toml"
fi

echo ""
log "Listo. Recarga con: source ~/.bashrc"
echo "Para herramientas modernas opcionales: ./install-tools.sh"
