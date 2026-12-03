# Dotfiles de productividad (Pop!_OS 22.04 / Ubuntu)

Dotfiles para un entorno de terminal productivo en **Pop!_OS 22.04 (bash + GNOME)**, con aliases, historial mejorado, completado readline, config de Git y prompt Starship opcional.

## Qué incluye

| Archivo | Destino | Propósito |
|---|---|---|
| `.bashrc` | `~/.bashrc` | Historial grande, `autocd`, prompt color, PATH local, funciones `mkcd`/`extract` |
| `.bash_aliases` | `~/.bash_aliases` | Aliases de navegación, git, apt, sistema, python; integra fzf/zoxide/starship/eza/bat si existen |
| `.inputrc` | `~/.inputrc` | Completar case-insensitive, flechas buscan en historial por prefijo |
| `.gitconfig` | `~/.gitconfig` | Alias git, default branch `main`, prune, colores (se **copia**, no symlink) |
| `.config/starship.toml` | `~/.config/starship.toml` | Prompt minimalista con git/python/node/rust/cmd_duration |
| `install.sh` | - | Crea symlinks con backup automático |
| `install-tools.sh` | - | Instala herramientas CLI modernas (apt + instaladores oficiales) |

## Cómo lo hice (proceso)

1. **Inspeccioné el sistema**: confirmé `Pop!_OS 22.04`, `bash`, `GNOME`, `git` instalado; sin `zsh/fzf/rg/bat/eza/zoxide/starship`.
2. **Busqué referencias** de dotfiles/productividad: Mathias Bynens y Jess Fraz (aliases clásicos), repos de Pop!_OS post-install, y prácticas modernas (fzf, ripgrep, bat, eza, zoxide, starship).
3. **Adapté a este entorno**: bash (no zsh), apt/Pop!_OS, aliases compatibles con Ubuntu (`batcat`/`fdfind`), sin sobreescribir configuraciones sensibles sin backup.
4. **Diseñé seguridad**: `install.sh` hace backup en `~/.dotfiles_backup_<timestamp>/`, soporta `--dry-run`, y `.gitconfig` se copia para que el usuario ponga su nombre/email.
5. **Hice integración condicional**: los aliases detectan si existen `eza/bat/rg/fd/zoxide/fzf/starship` y solo entonces activan reemplazos/inits.

## Instalación

### 1) Revisar y aplicar dotfiles

```bash
cd ~/prog/dotfiles
./install.sh --dry-run   # ver qué haría
./install.sh             # aplicar (hace backup)
source ~/.bashrc
```

### 2) Configurar tu identidad Git

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu@email.com"
```

### 3) Instalar herramientas modernas (opcional pero recomendado)

```bash
cd ~/prog/dotfiles
./install-tools.sh
```

Esto instala desde apt: `fzf`, `ripgrep`, `bat`, `fd-find`, `xclip`, `htop`, etc. También intenta instalar `zoxide` y `starship` con sus instaladores oficiales. Para `eza` en 22.04 puede requerir añadir repo (el script imprime instrucciones).

## Herramientas recomendadas

| Herramienta | Reemplaza/mejora | Por qué |
|---|---|---|
| `fzf` | búsqueda interactiva | Ctrl+R/historial, búsqueda de archivos |
| `ripgrep` (`rg`) | `grep` | Mucho más rápido, respeta `.gitignore` |
| `bat` | `cat` | Syntax highlight, números de línea |
| `fd` | `find` | Sintaxis simple, rápido |
| `eza` | `ls` | Iconos, git status, tree |
| `zoxide` | `cd` | Salta a directorios por frecuencia |
| `starship` | prompt | Prompt rápido, info de git/lenguajes |

## Atajos/aliases clave

- Navegación: `.. ... .... -`
- Git: `gs ga gaa gcm gp gpl gl gd gsw`
- Sistema: `upd upg install ports psg mem disk topcpu topmem`
- Utilidad: `mkcd foo`, `extract archivo.tar.gz`, `reload`, `please`
- Seguridad: `cp -iv`, `mv -iv`, `rm -I`

## Personalización

- Edita `~/.bash_aliases` para agregar tus alias.
- Edita `~/.config/starship.toml` para cambiar el prompt.
- No edites directamente los symlinks si quieres versionar cambios: edita en `~/prog/dotfiles/` y vuelve a enlazar/commitear.

## Referencias

- [Mathias Bynens dotfiles](https://github.com/mathiasbynens/dotfiles) — aliases y convenciones bash/mac/linux.
- [Jess Fraz dotfiles](https://github.com/jessfraz/dotfiles) — aliases prácticos y enfoque portable.
- [geraldohomero/post-install-pop-os](https://github.com/geraldohomero/post-install-pop-os) — ideas de post-install para Pop!_OS.
- [Starship](https://starship.rs/config/) — configuración de prompt.
- [zoxide](https://github.com/ajeetdsouza/zoxide) — smarter cd.
- [Modern Unix tools](https://github.com/ibraheemdev/modern-unix) — panorama de herramientas CLI modernas.

## Nota

Probado conceptualmente para Pop!_OS 22.04 / Ubuntu 22.04 con bash. Revisa los scripts antes de ejecutarlos, especialmente `install-tools.sh` que usa `sudo apt` e instaladores remotos por `curl`.
