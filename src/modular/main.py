#!/usr/bin/env python3
"""Punto de entrada del RPG de terminal."""

from game import Game


def main() -> None:
    try:
        Game().run()
    except KeyboardInterrupt:
        print("\n\nSaliendo del juego. ¡Hasta pronto!")


if __name__ == "__main__":
    main()
