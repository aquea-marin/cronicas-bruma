**Idiomas / Languages / Langues:** [Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

---
# Crónicas de Bruma

![Banner](assets/banner.svg)

![Logo](assets/logo.svg)

**Crónicas de Bruma** es un RPG de terminal hecho en Python. Incluye combate por turnos, diálogos, misiones, XP/niveles, zonas, enemigos (goblins, bandidos, esqueletos, dragones) y una versión con interfaz `curses` con modo inmersivo que cambia colores según el escenario.

> Proyecto educativo: código simple, ejecutable en Linux, macOS y Windows.

## Características

- **Tutorial inicial**: la primera vez que entras, el juego te explica qué tienes que hacer.
- **Combate por turnos**: Atacar, Habilidad, Objeto, Defender, Huir.
- **Progresión**: XP, niveles, mejora de estadísticas.
- **Misiones y diálogos**: NPCs, objetivos, recompensas.
- **Mundo**: Pueblo de Bruma, Bosque Susurrante, Cueva de los Goblins, Camino de la Montaña, Cima del Dragón.
- **Enemigos**: goblin, lobo, bandido, esqueleto, dragón joven, Jefe Goblin, Dragón anciano.
- **Versiones**:
  - `src/rpg_unificado.py`: todo en un solo archivo.
  - `src/rpg_curses.py`: interfaz decorada con curses + modo inmersivo.
  - `src/modular/`: versión separada por módulos.

## Instalación con un click

### Linux / macOS

```bash
chmod +x install.sh
./install.sh
```

### Windows

Doble click en `install.bat` (o ejecútalo desde CMD/PowerShell).

El instalador crea un entorno virtual `.venv` e instala dependencias opcionales desde `requirements.txt`.

## Ejecutar

### Linux / macOS

```bash
./scripts/run.sh          # versión unificada
./scripts/run-curses.sh   # versión curses inmersiva
```

### Windows

```bat
scripts\run.bat
scripts\run-curses.bat
```

### Ejecución directa

```bash
python3 src/rpg_unificado.py
python3 src/rpg_curses.py
```

## Estructura del proyecto

```text
cronicas-bruma/
├── assets/
│   ├── banner.svg
│   └── logo.svg
├── docs/
│   ├── GUIA_PYTHON.md          # Guía para aprender Python
│   ├── COMO_LO_HICE.md         # Cómo se construyó el proyecto
│   └── PUBLICAR_EN_GITHUB.md   # Cómo subirlo a GitHub
├── dotfiles/                   # Dotfiles de productividad (bonus)
├── scripts/
│   ├── install.sh
│   ├── install.bat
│   ├── run.sh
│   ├── run-curses.sh
│   ├── run.bat
│   └── run-curses.bat
├── src/
│   ├── rpg_unificado.py        # Juego en un solo archivo
│   ├── rpg_curses.py           # Juego con curses/mode inmersivo
│   └── modular/                # Versión modular
│       ├── main.py
│       ├── game.py
│       ├── combat.py
│       ├── entities.py
│       ├── world.py
│       └── ui.py
├── .gitignore
├── install.sh                  # Wrapper un click
├── install.bat                 # Wrapper un click
├── LICENSE
├── README.md
└── requirements.txt
```

## Requisitos

- Python 3.10+ recomendado.
- Linux/macOS: `curses` normalmente incluido.
- Windows: `windows-curses` (se instala con `requirements.txt`/`install.bat`).

## Documentación

- [Guía de Python](docs/GUIA_PYTHON.md)
- [Cómo lo hice](docs/COMO_LO_HICE.md)
- [Publicar en GitHub](docs/PUBLICAR_EN_GITHUB.md)

## Créditos

Creado como proyecto educativo de RPG en terminal. Puedes modificarlo, agregar zonas, enemigos, misiones o una GUI.
