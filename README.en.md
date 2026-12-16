**Idiomas / Languages / Langues:** [Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

---
# Chronicles of Mist

![Banner](assets/banner.svg)

![Logo](assets/logo.svg)

**Chronicles of Mist** is a terminal RPG made in Python. It includes turn-based combat, dialogues, quests, XP/levels, zones, enemies (goblins, bandits, skeletons, dragons) and a `curses` UI version with an immersive mode that changes colors depending on the scene.

> Educational project: simple code, runnable on Linux, macOS and Windows.

## Features

- **Initial tutorial**: the first time you enter, the game explains what to do.
- **Turn-based combat**: Attack, Skill, Item, Defend, Flee.
- **Progression**: XP, levels, stat upgrades.
- **Quests and dialogues**: NPCs, objectives, rewards.
- **World**: Mist Village, Whispering Forest, Goblin Cave, Mountain Road, Dragon Peak.
- **Enemies**: goblin, wolf, bandit, skeleton, young dragon, Goblin Boss, Ancient Dragon.
- **Versions**:
  - `src/rpg_unificado.py`: everything in a single file.
  - `src/rpg_curses.py`: curses-decorated UI + immersive mode.
  - `src/modular/`: version split into modules.

## One-click install

### Linux / macOS

```bash
chmod +x install.sh
./install.sh
```

### Windows

Double-click `install.bat` (or run it from CMD/PowerShell).

The installer creates a `.venv` virtual environment and installs optional dependencies from `requirements.txt`.

## Run

### Linux / macOS

```bash
./scripts/run.sh          # unified version
./scripts/run-curses.sh   # immersive curses version
```

### Windows

```bat
scripts\run.bat
scripts\run-curses.bat
```

### Direct run

```bash
python3 src/rpg_unificado.py
python3 src/rpg_curses.py
```

## Project structure

```text
cronicas-bruma/
├── assets/
│   ├── banner.svg
│   └── logo.svg
├── docs/
│   ├── GUIA_PYTHON.md          # Guide to learn Python
│   ├── COMO_LO_HICE.md         # How the project was built
│   └── PUBLICAR_EN_GITHUB.md   # How to publish it on GitHub
├── dotfiles/                   # Productivity dotfiles (bonus)
├── scripts/
│   ├── install.sh
│   ├── install.bat
│   ├── run.sh
│   ├── run-curses.sh
│   ├── run.bat
│   └── run-curses.bat
├── src/
│   ├── rpg_unificado.py        # Game in a single file
│   ├── rpg_curses.py           # Game with curses/immersive mode
│   └── modular/                # Modular version
│       ├── main.py
│       ├── game.py
│       ├── combat.py
│       ├── entities.py
│       ├── world.py
│       └── ui.py
├── .gitignore
├── install.sh                  # One-click wrapper
├── install.bat                 # One-click wrapper
├── LICENSE
├── README.md
└── requirements.txt
```

## Requirements

- Python 3.10+ recommended.
- Linux/macOS: `curses` usually included.
- Windows: `windows-curses` (installed via `requirements.txt`/`install.bat`).

## Documentation

- [Python Guide](docs/GUIA_PYTHON.md) (Spanish)
- [How I built it](docs/COMO_LO_HICE.md) (Spanish)
- [Publish on GitHub](docs/PUBLICAR_EN_GITHUB.md) (Spanish)

## Credits

Created as an educational terminal RPG project. You can modify it, add zones, enemies, quests, or a GUI.
