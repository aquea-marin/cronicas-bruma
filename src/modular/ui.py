#!/usr/bin/env python3
"""Utilidades de interfaz para terminal."""

import os
import sys
import time
import textwrap


class Color:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"


def supports_color() -> bool:
    return sys.stdout.isatty() and os.environ.get("TERM", "") != "dumb"


USE_COLOR = supports_color()


def c(text: str, color: str) -> str:
    if not USE_COLOR:
        return text
    return f"{color}{text}{Color.RESET}"


def clear() -> None:
    os.system("clear" if os.name != "nt" else "cls")


def pause(msg: str = "Pulsa Enter para continuar...") -> None:
    input(c(msg, Color.DIM))


def slow_print(text: str, delay: float = 0.012) -> None:
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write("\n")
    sys.stdout.flush()


def line(char: str = "-", width: int = 60) -> str:
    return char * width


def title(text: str) -> None:
    bar = line("=", 60)
    print(c(bar, Color.CYAN))
    print(c(text.center(60), Color.BOLD + Color.BRIGHT_CYAN))
    print(c(bar, Color.CYAN))


def subtitle(text: str) -> None:
    print(c(f"\n-- {text} --", Color.BRIGHT_YELLOW))


def wrap(text: str, width: int = 58) -> str:
    return "\n".join(textwrap.wrap(text, width=width))


def prompt_choice(options, prompt: str = "Elige una opción") -> int:
    """Muestra opciones numeradas y devuelve el índice seleccionado (0-based)."""
    for i, opt in enumerate(options, 1):
        print(f"  {c(str(i), Color.BRIGHT_GREEN)}. {opt}")
    while True:
        raw = input(c(f"{prompt}: ", Color.BOLD)).strip()
        if raw.isdigit():
            idx = int(raw) - 1
            if 0 <= idx < len(options):
                return idx
        print(c(f"Ingresa un número entre 1 y {len(options)}.", Color.RED))


def prompt_text(prompt: str) -> str:
    while True:
        value = input(c(f"{prompt}: ", Color.BOLD)).strip()
        if value:
            return value
        print(c("No puede estar vacío.", Color.RED))


def bar(current: int, maximum: int, width: int = 20, fill_color: str = Color.GREEN) -> str:
    maximum = max(1, maximum)
    ratio = max(0.0, min(1.0, current / maximum))
    filled = int(round(width * ratio))
    empty = width - filled
    return c("█" * filled, fill_color) + c("░" * empty, Color.DIM)


def format_stats(entity) -> str:
    hp_color = Color.GREEN if entity.hp > entity.max_hp * 0.35 else Color.RED
    hp = f"HP {entity.hp}/{entity.max_hp} [{bar(entity.hp, entity.max_hp, fill_color=hp_color)}]"
    mp = f"MP {entity.mp}/{entity.max_mp} [{bar(entity.mp, entity.max_mp, fill_color=Color.BLUE)}]"
    return f"{c(entity.name, Color.BOLD)} Nv.{entity.level} | {hp} | {mp}"
