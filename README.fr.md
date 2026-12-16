**Idiomas / Languages / Langues:** [Español](README.md) · [English](README.en.md) · [Français](README.fr.md)

---
# Chroniques de Brume

![Bannière](assets/banner.svg)

![Logo](assets/logo.svg)

**Chroniques de Brume** est un RPG de terminal fait en Python. Il inclut des combats au tour par tour, des dialogues, des quêtes, XP/niveaux, des zones, des ennemis (gobelins, bandits, squelettes, dragons) et une version avec interface `curses` avec un mode immersif qui change les couleurs selon le décor.

> Projet éducatif : code simple, exécutable sur Linux, macOS et Windows.

## Caractéristiques

- **Tutoriel initial** : la première fois que vous entrez, le jeu explique quoi faire.
- **Combat au tour par tour** : Attaquer, Compétence, Objet, Défendre, Fuir.
- **Progression** : XP, niveaux, amélioration des statistiques.
- **Quêtes et dialogues** : PNJ, objectifs, récompenses.
- **Monde** : Village de Brume, Forêt Murmurante, Grotte des Gobelins, Chemin de la Montagne, Cime du Dragon.
- **Ennemis** : gobelin, loup, bandit, squelette, jeune dragon, Chef Gobelin, Dragon ancien.
- **Versions** :
  - `src/rpg_unificado.py` : tout dans un seul fichier.
  - `src/rpg_curses.py` : interface décorée avec curses + mode immersif.
  - `src/modular/` : version séparée en modules.

## Installation en un clic

### Linux / macOS

```bash
chmod +x install.sh
./install.sh
```

### Windows

Double-cliquez sur `install.bat` (ou exécutez-le depuis CMD/PowerShell).

L'installateur crée un environnement virtuel `.venv` et installe les dépendances optionnelles depuis `requirements.txt`.

## Exécuter

### Linux / macOS

```bash
./scripts/run.sh          # version unifiée
./scripts/run-curses.sh   # version curses immersive
```

### Windows

```bat
scripts\run.bat
scripts\run-curses.bat
```

### Exécution directe

```bash
python3 src/rpg_unificado.py
python3 src/rpg_curses.py
```

## Structure du projet

```text
cronicas-bruma/
├── assets/
│   ├── banner.svg
│   └── logo.svg
├── docs/
│   ├── GUIA_PYTHON.md          # Guide pour apprendre Python
│   ├── COMO_LO_HICE.md         # Comment le projet a été construit
│   └── PUBLICAR_EN_GITHUB.md   # Comment le publier sur GitHub
├── dotfiles/                   # Dotfiles de productivité (bonus)
├── scripts/
│   ├── install.sh
│   ├── install.bat
│   ├── run.sh
│   ├── run-curses.sh
│   ├── run.bat
│   └── run-curses.bat
├── src/
│   ├── rpg_unificado.py        # Jeu en un seul fichier
│   ├── rpg_curses.py           # Jeu avec curses/mode immersif
│   └── modular/                # Version modulaire
│       ├── main.py
│       ├── game.py
│       ├── combat.py
│       ├── entities.py
│       ├── world.py
│       └── ui.py
├── .gitignore
├── install.sh                  # Wrapper en un clic
├── install.bat                 # Wrapper en un clic
├── LICENSE
├── README.md
└── requirements.txt
```

## Prérequis

- Python 3.10+ recommandé.
- Linux/macOS : `curses` généralement inclus.
- Windows : `windows-curses` (installé via `requirements.txt`/`install.bat`).

## Documentation

- [Guide Python](docs/GUIA_PYTHON.md) (espagnol)
- [Comment je l'ai fait](docs/COMO_LO_HICE.md) (espagnol)
- [Publier sur GitHub](docs/PUBLICAR_EN_GITHUB.md) (espagnol)

## Crédits

Créé comme projet éducatif de RPG en terminal. Vous pouvez le modifier, ajouter des zones, des ennemis, des quêtes ou une GUI.
