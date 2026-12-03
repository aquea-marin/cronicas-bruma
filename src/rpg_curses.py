#!/usr/bin/env python3
"""
Crónicas de Bruma - RPG de terminal con curses.
Compatible con Linux, macOS y Windows (Windows: pip install windows-curses).

Incluye: tutorial, diálogos, combate, misiones, XP/niveles, zonas, tienda,
jefes, y modo inmersivo que cambia los colores según el escenario.
"""

from __future__ import annotations

import curses
import random
import textwrap
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


# =============================
# DATOS
# =============================

@dataclass
class Item:
    name: str
    kind: str  # potion, weapon, quest
    description: str
    value: int = 0
    power: int = 0


@dataclass
class Ability:
    name: str
    description: str
    mp_cost: int
    power_multiplier: float
    kind: str = "damage"  # damage, heal, heal_mp


@dataclass
class Enemy:
    name: str
    level: int
    max_hp: int
    hp: int
    max_mp: int
    mp: int
    attack: int
    defense: int
    xp_reward: int
    gold_reward: int
    kind: str
    abilities: List[Ability] = field(default_factory=list)
    description: str = ""
    boss: bool = False

    def is_alive(self) -> bool:
        return self.hp > 0


@dataclass
class Mission:
    id: str
    name: str
    description: str
    objective_text: str
    goal: Dict[str, int]
    reward_xp: int
    reward_gold: int
    reward_items: List[Item] = field(default_factory=list)
    unlock_flag: Optional[str] = None


@dataclass
class Zone:
    id: str
    name: str
    description: str
    connections: List[str]
    danger: int
    encounter_table: List[str]
    boss_kind: Optional[str] = None
    mission_ids: List[str] = field(default_factory=list)
    npc_dialogue: List[str] = field(default_factory=list)
    shop: bool = False
    # immersive theme: (fg, bg, accent_pair_fg)
    theme_fg: int = curses.COLOR_WHITE
    theme_bg: int = curses.COLOR_BLACK
    theme_accent: int = curses.COLOR_CYAN


# =============================
# CONTENIDO
# =============================

def build_missions() -> Dict[str, Mission]:
    return {
        "m_goblins": Mission(
            id="m_goblins", name="Limpieza en la cueva",
            description="Los goblins han estado robando provisiones del pueblo.",
            objective_text="Derrota 3 goblins.", goal={"kill:goblin": 3},
            reward_xp=120, reward_gold=60,
            reward_items=[Item("Poción media", "potion", "Restaura 60 HP.", 30, 60)],
            unlock_flag="cueva_segura",
        ),
        "m_jefe_goblin": Mission(
            id="m_jefe_goblin", name="El rey de la basura",
            description="El jefe goblin dirige las incursiones desde el fondo de la cueva.",
            objective_text="Derrota al Jefe Goblin.", goal={"kill:goblin_jefe": 1},
            reward_xp=180, reward_gold=100,
            reward_items=[Item("Espada afilada", "weapon", "Una espada mejorada (+3 ATK).", 80, 3)],
            unlock_flag="jefe_goblin_muerto",
        ),
        "m_dragon": Mission(
            id="m_dragon", name="Fuego en la montaña",
            description="Un dragón anciano amenaza las tierras desde la cima.",
            objective_text="Derrota al Dragón anciano.", goal={"kill:dragon_anciano": 1},
            reward_xp=500, reward_gold=350,
            reward_items=[Item("Amuleto del héroe", "quest", "Prueba de tu victoria sobre el dragón.", 0, 0)],
            unlock_flag="dragon_derrotado",
        ),
    }


def build_zones() -> Dict[str, Zone]:
    return {
        "pueblo": Zone(
            "pueblo", "Pueblo de Bruma",
            "Un pequeño pueblo rodeado de bosques. Hogares cálidos iluminan la niebla.",
            ["bosque", "tienda"], 0, [],
            mission_ids=["m_goblins", "m_jefe_goblin", "m_dragon"],
            npc_dialogue=[
                "Anciana: 'Viajero, los goblins salen de la cueva del bosque. Ten cuidado.'",
                "Herrero: 'Si traes botín, quizá pueda forjar algo para ti.'",
                "Niño: '¡Dicen que hay un dragón en la montaña! Yo lo vería... desde lejos.'",
            ],
            shop=True, theme_fg=curses.COLOR_WHITE, theme_bg=curses.COLOR_BLACK, theme_accent=curses.COLOR_CYAN,
        ),
        "tienda": Zone(
            "tienda", "Tienda de la Alquimista",
            "Frascos burbujeantes y hierbas secas. Un aroma dulce llena el aire.",
            ["pueblo"], 0, [], shop=True,
            theme_fg=curses.COLOR_WHITE, theme_bg=curses.COLOR_BLACK, theme_accent=curses.COLOR_MAGENTA,
        ),
        "bosque": Zone(
            "bosque", "Bosque Susurrante",
            "Árboles altos ocultan el sol. Sombras verdes se mueven entre los arbustos.",
            ["pueblo", "cueva", "camino"], 1, ["lobo", "goblin", "bandido"],
            theme_fg=curses.COLOR_GREEN, theme_bg=curses.COLOR_BLACK, theme_accent=curses.COLOR_GREEN,
        ),
        "cueva": Zone(
            "cueva", "Cueva de los Goblins",
            "Humedad, eco y olor a goblin. Antorchas improvisadas parpadean en la oscuridad.",
            ["bosque"], 2, ["goblin", "goblin", "esqueleto"], boss_kind="goblin_jefe",
            theme_fg=curses.COLOR_YELLOW, theme_bg=curses.COLOR_BLACK, theme_accent=curses.COLOR_YELLOW,
        ),
        "camino": Zone(
            "camino", "Camino de la Montaña",
            "El viento se vuelve frío y gris. La cima humea a lo lejos.",
            ["bosque", "montana"], 2, ["bandido", "esqueleto", "lobo"],
            theme_fg=curses.COLOR_WHITE, theme_bg=curses.COLOR_BLACK, theme_accent=curses.COLOR_BLUE,
        ),
        "montana": Zone(
            "montana", "Cima del Dragón",
            "Rocas ennegrecidas y calor infernal. El cielo se tiñe de rojo por las brasas.",
            ["camino"], 3, ["esqueleto", "dragon_joven"], boss_kind="dragon_anciano",
            theme_fg=curses.COLOR_RED, theme_bg=curses.COLOR_BLACK, theme_accent=curses.COLOR_RED,
        ),
    }


SHOP_ITEMS = [
    Item("Poción pequeña", "potion", "Restaura 35 HP.", 15, 35),
    Item("Poción media", "potion", "Restaura 60 HP.", 30, 60),
    Item("Éter", "potion", "Restaura 25 MP.", 25, 25),
]

TUTORIAL_LINES = [
    "Bienvenido a Bruma. Antes de partir, escucha estos consejos:",
    "1. Tienes que revisar 'Misiones / NPC' en el pueblo para ver tus objetivos.",
    "2. Tienes que usar 'Explorar zona' en zonas peligrosas para buscar enemigos y tesoros.",
    "3. Tienes que usar 'Viajar' para moverte entre zonas conectadas del mapa.",
    "4. Tienes que pelear con estrategia: Atacar, Habilidad, Objeto, Defender o Huir.",
    "5. Tienes que vigilar tu HP y MP; si caes, despertarás en el pueblo con penalización.",
    "6. Tienes que ganar XP en combates para subir de nivel y mejorar tus estadísticas.",
    "7. Tienes que usar la Tienda y la Posada en el pueblo para prepararte.",
    "8. Tienes que derrotar jefes para avanzar en la historia principal.",
    "9. Tu primer objetivo es viajar al Bosque y derrotar goblins para la misión inicial.",
]


# =============================
# LÓGICA DE JUEGO
# =============================

class Player:
    def __init__(self, name: str, archetype: str):
        self.name = name
        self.archetype = archetype
        self.level = 1
        self.xp = 0
        self.xp_to_next = 100
        self.gold = 30
        self.inventory: List[Item] = [
            Item("Poción pequeña", "potion", "Restaura 35 HP.", 15, 35),
            Item("Poción pequeña", "potion", "Restaura 35 HP.", 15, 35),
        ]
        self.status_effects = {"defending": False}
        self.missions_completed: set = set()
        self.flags: set = set()
        self.kills: dict = {}
        base = {
            "Guerrero": {"hp": 120, "mp": 25, "atk": 16, "def": 8},
            "Mago": {"hp": 90, "mp": 60, "atk": 12, "def": 5},
            "Pícaro": {"hp": 100, "mp": 35, "atk": 14, "def": 6},
        }[archetype]
        self.max_hp = base["hp"]
        self.hp = base["hp"]
        self.max_mp = base["mp"]
        self.mp = base["mp"]
        self.attack = base["atk"]
        self.defense = base["def"]
        self.abilities = self._abilities()

    def _abilities(self) -> List[Ability]:
        common = [Ability("Golpe fuerte", "Un ataque físico potente.", 5, 1.6, "damage")]
        specific = {
            "Guerrero": [
                Ability("Embestida", "Carga brutal.", 8, 1.9, "damage"),
                Ability("Grito de guerra", "Recupera algo de MP.", 0, 0.5, "heal_mp"),
            ],
            "Mago": [
                Ability("Bola de fuego", "Daño mágico abrasador.", 12, 2.1, "damage"),
                Ability("Curación", "Recupera vida con magia.", 10, 0.0, "heal"),
            ],
            "Pícaro": [
                Ability("Puñalada", "Ataque preciso y letal.", 8, 2.0, "damage"),
                Ability("Bomba de humo", "Recupera un poco de HP.", 6, 0.0, "heal"),
            ],
        }
        return common + specific[self.archetype]

    def is_alive(self) -> bool:
        return self.hp > 0

    def heal(self, amount: int) -> int:
        before = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - before

    def restore_mp(self, amount: int) -> int:
        before = self.mp
        self.mp = min(self.max_mp, self.mp + amount)
        return self.mp - before

    def add_xp(self, amount: int) -> List[str]:
        logs = [f"Ganas {amount} XP."]
        self.xp += amount
        while self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            logs.extend(self.level_up())
        return logs

    def level_up(self) -> List[str]:
        self.level += 1
        self.xp_to_next = int(self.xp_to_next * 1.35 + 20)
        hp_gain = 12 if self.archetype == "Guerrero" else 9
        mp_gain = 10 if self.archetype == "Mago" else 6
        self.max_hp += hp_gain
        self.max_mp += mp_gain
        self.attack += 3
        self.defense += 2
        self.hp = self.max_hp
        self.mp = self.max_mp
        return [
            f"¡Subes a nivel {self.level}!",
            f"+{hp_gain} HP, +{mp_gain} MP, +3 ATK, +2 DEF. HP/MP restaurados.",
        ]


def make_enemy(kind: str, level: int = 1, boss: bool = False) -> Enemy:
    templates = {
        "goblin": {"name": "Goblin", "hp": 45, "mp": 10, "atk": 10, "def": 3, "xp": 30, "gold": 12,
                   "desc": "Pequeño, rápido y malhumorado.", "abilities": [Ability("Cuchillazo sucio", "Ataque rápido.", 3, 1.3)]},
        "goblin_jefe": {"name": "Jefe Goblin", "hp": 90, "mp": 20, "atk": 14, "def": 5, "xp": 80, "gold": 45,
                        "desc": "El goblin más grande y feo de la cueva.", "abilities": [Ability("Golpe de garrote", "Aplasta.", 5, 1.6)]},
        "lobo": {"name": "Lobo salvaje", "hp": 55, "mp": 8, "atk": 12, "def": 4, "xp": 35, "gold": 10,
                 "desc": "Sus colmillos buscan tu garganta.", "abilities": [Ability("Mordisco", "Muerde con ferocidad.", 2, 1.4)]},
        "bandido": {"name": "Bandido", "hp": 65, "mp": 15, "atk": 13, "def": 5, "xp": 45, "gold": 25,
                    "desc": "Quiere tu oro, o tu vida.", "abilities": [Ability("Ataque artero", "Golpe sucio.", 4, 1.5)]},
        "esqueleto": {"name": "Esqueleto", "hp": 70, "mp": 12, "atk": 14, "def": 6, "xp": 55, "gold": 20,
                      "desc": "Huesos animados por magia oscura.", "abilities": [Ability("Hueso afilado", "Lanza fragmento.", 3, 1.4)]},
        "dragon_joven": {"name": "Dragón joven", "hp": 140, "mp": 40, "atk": 20, "def": 10, "xp": 180, "gold": 120,
                         "desc": "Sus escamas brillan como brasas.", "abilities": [Ability("Aliento de fuego", "Llamas.", 10, 1.8), Ability("Garra dragón", "Zarpazo.", 5, 1.5)]},
        "dragon_anciano": {"name": "Dragón anciano", "hp": 220, "mp": 60, "atk": 28, "def": 14, "xp": 400, "gold": 300,
                           "desc": "El terror antiguo de las montañas.", "abilities": [Ability("Aliento infernal", "Fuego antiguo.", 12, 2.0), Ability("Golpe de cola", "Sacude el suelo.", 8, 1.7)]},
    }
    t = templates[kind]
    scale = 1 + (level - 1) * 0.18
    hp = int(t["hp"] * scale)
    mp = int(t["mp"] * scale)
    name = t["name"] + (" [JEFE]" if boss and not t["name"].startswith("Jefe") else "")
    return Enemy(
        name=name, level=level, max_hp=hp, hp=hp, max_mp=mp, mp=mp,
        attack=int(t["atk"] * scale), defense=int(t["def"] * scale),
        xp_reward=int(t["xp"] * scale * (1.5 if boss else 1.0)),
        gold_reward=int(t["gold"] * scale * (1.5 if boss else 1.0)),
        kind=kind, abilities=list(t["abilities"]), description=t["desc"],
        boss=boss or kind in {"goblin_jefe", "dragon_anciano"},
    )


def calc_damage(atk: int, deff: int, mult: float = 1.0) -> int:
    base = max(1, atk * mult - deff * 0.5)
    return max(1, int(base * random.uniform(0.85, 1.15)))


def mission_progress(player: Player, mission: Mission) -> Tuple[int, int, bool]:
    done = True
    cur_total = goal_total = 0
    for key, target in mission.goal.items():
        goal_total += target
        if key.startswith("kill:"):
            cur = min(player.kills.get(key.split(":", 1)[1], 0), target)
        elif key.startswith("flag:"):
            cur = 1 if key.split(":", 1)[1] in player.flags else 0
        else:
            cur = 0
        cur_total += cur
        if cur < target:
            done = False
    return cur_total, goal_total, done


def can_turn_in(player: Player, mission: Mission) -> bool:
    _, _, done = mission_progress(player, mission)
    return done and mission.id not in player.missions_completed


def is_mission_visible(player: Player, mission_id: str) -> bool:
    if mission_id == "m_goblins":
        return True
    if mission_id == "m_jefe_goblin":
        return "m_goblins" in player.missions_completed or player.kills.get("goblin", 0) >= 1
    if mission_id == "m_dragon":
        return "m_jefe_goblin" in player.missions_completed
    return True


# =============================
# UI CURSES
# =============================

PAIR_TEXT = 1
PAIR_ACCENT = 2
PAIR_GOOD = 3
PAIR_BAD = 4
PAIR_WARN = 5
PAIR_DIM = 6
PAIR_TITLE = 7
PAIR_HEADER = 8


class CursesUI:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.immersive = True
        self.messages: List[Tuple[str, int]] = []
        self.current_zone: Optional[Zone] = None
        curses.curs_set(0)
        self.stdscr.nodelay(False)
        self.stdscr.keypad(True)
        self._init_colors()

    def _init_colors(self):
        curses.start_color()
        try:
            curses.use_default_colors()
        except curses.error:
            pass
        # default pairs; will be refreshed per zone
        self.apply_theme(None)

    def apply_theme(self, zone: Optional[Zone]):
        self.current_zone = zone
        if not self.immersive or zone is None:
            fg, bg, accent = curses.COLOR_WHITE, curses.COLOR_BLACK, curses.COLOR_CYAN
        else:
            fg, bg, accent = zone.theme_fg, zone.theme_bg, zone.theme_accent
        # Try setting terminal background; some terminals support this
        try:
            curses.assume_default_colors(fg, bg)
        except curses.error:
            pass
        def init(pair, f, b):
            try:
                curses.init_pair(pair, f, b)
            except curses.error:
                curses.init_pair(pair, curses.COLOR_WHITE, -1)
        init(PAIR_TEXT, fg, -1)
        init(PAIR_ACCENT, accent, -1)
        init(PAIR_GOOD, curses.COLOR_GREEN, -1)
        init(PAIR_BAD, curses.COLOR_RED, -1)
        init(PAIR_WARN, curses.COLOR_YELLOW, -1)
        init(PAIR_DIM, curses.COLOR_WHITE, -1)
        init(PAIR_TITLE, curses.COLOR_BLACK, accent if accent != curses.COLOR_BLACK else curses.COLOR_CYAN)
        init(PAIR_HEADER, accent, -1)

    def resize_check(self):
        h, w = self.stdscr.getmaxyx()
        if h < 24 or w < 80:
            self.stdscr.erase()
            msg = "Agrandar terminal a 80x24 mínimo"
            self.stdscr.addstr(max(0, h // 2), max(0, (w - len(msg)) // 2), msg[: max(0, w - 1)])
            self.stdscr.refresh()
            self.stdscr.getch()
            return False
        return True

    def draw_frame(self, title_text: str, subtitle_text: str = ""):
        self.stdscr.erase()
        h, w = self.stdscr.getmaxyx()
        # border
        try:
            self.stdscr.attron(curses.color_pair(PAIR_ACCENT))
            self.stdscr.box()
            self.stdscr.attroff(curses.color_pair(PAIR_ACCENT))
        except curses.error:
            pass
        # title
        t = f" {title_text} "
        x = max(2, (w - len(t)) // 2)
        try:
            self.stdscr.attron(curses.color_pair(PAIR_TITLE) | curses.A_BOLD)
            self.stdscr.addstr(0, x, t[: max(0, w - x - 2)])
            self.stdscr.attroff(curses.color_pair(PAIR_TITLE) | curses.A_BOLD)
        except curses.error:
            pass
        if subtitle_text:
            s = subtitle_text[: max(0, w - 4)]
            try:
                self.stdscr.attron(curses.color_pair(PAIR_HEADER))
                self.stdscr.addstr(1, 2, s)
                self.stdscr.attroff(curses.color_pair(PAIR_HEADER))
            except curses.error:
                pass
        return h, w

    def add_msg(self, text: str, kind: str = "text"):
        pair = {
            "text": PAIR_TEXT, "accent": PAIR_ACCENT, "good": PAIR_GOOD,
            "bad": PAIR_BAD, "warn": PAIR_WARN, "dim": PAIR_DIM,
        }.get(kind, PAIR_TEXT)
        self.messages.append((text, pair))
        if len(self.messages) > 60:
            self.messages = self.messages[-60:]

    def wrap_lines(self, text: str, width: int) -> List[str]:
        lines = []
        for raw in text.splitlines() or [""]:
            wrapped = textwrap.wrap(raw, width=width) or [""]
            lines.extend(wrapped)
        return lines

    def draw_panel(self, y: int, x: int, h: int, w: int, title_text: str):
        if h < 3 or w < 10:
            return
        try:
            win = self.stdscr.derwin(h, w, y, x)
            win.attron(curses.color_pair(PAIR_ACCENT))
            win.box()
            win.attroff(curses.color_pair(PAIR_ACCENT))
            win.attron(curses.color_pair(PAIR_HEADER) | curses.A_BOLD)
            win.addstr(0, 2, f" {title_text} "[: w - 4])
            win.attroff(curses.color_pair(PAIR_HEADER) | curses.A_BOLD)
        except curses.error:
            return

    def put(self, y: int, x: int, text: str, pair: int = PAIR_TEXT, attr: int = 0):
        h, w = self.stdscr.getmaxyx()
        if y < 0 or y >= h or x < 0 or x >= w:
            return
        try:
            self.stdscr.attron(curses.color_pair(pair) | attr)
            self.stdscr.addnstr(y, x, text, max(0, w - x - 1))
            self.stdscr.attroff(curses.color_pair(pair) | attr)
        except curses.error:
            pass

    def draw_bar(self, y: int, x: int, cur: int, mx: int, width: int, pair: int):
        mx = max(1, mx)
        ratio = max(0.0, min(1.0, cur / mx))
        filled = int(round(width * ratio))
        s = "█" * filled + "░" * (width - filled)
        self.put(y, x, s, pair)

    def wait_key(self, prompt: str = "Pulsa una tecla para continuar..."):
        h, w = self.stdscr.getmaxyx()
        self.put(h - 2, 2, prompt, PAIR_DIM)
        self.stdscr.refresh()
        self.stdscr.getch()

    def menu(self, title_text: str, subtitle_text: str, options: List[str], info_lines: List[str] = None) -> int:
        info_lines = info_lines or []
        sel = 0
        top = 0
        while True:
            if not self.resize_check():
                continue
            h, w = self.draw_frame(title_text, subtitle_text)
            info_h = min(max(5, len(info_lines) + 2), max(5, h // 3))
            self.draw_panel(2, 1, info_h, w - 2, "Info")
            iy = 3
            for line in info_lines[: info_h - 2]:
                self.put(iy, 3, line[: w - 6], PAIR_TEXT)
                iy += 1

            menu_y = 2 + info_h
            menu_h = h - menu_y - 4
            self.draw_panel(menu_y, 1, menu_h, w - 2, "Opciones")
            visible = max(1, menu_h - 2)
            if sel < top:
                top = sel
            if sel >= top + visible:
                top = sel - visible + 1
            for i in range(top, min(len(options), top + visible)):
                prefix = "> " if i == sel else "  "
                txt = f"{prefix}{i+1}. {options[i]}"
                pair = PAIR_ACCENT if i == sel else PAIR_TEXT
                attr = curses.A_BOLD if i == sel else 0
                self.put(menu_y + 1 + (i - top), 3, txt[: w - 6], pair, attr)

            self.put(h - 3, 2, "↑/↓ mover  Enter seleccionar  Esc salir", PAIR_DIM)
            self.stdscr.refresh()
            k = self.stdscr.getch()
            if k in (curses.KEY_UP, ord('k')):
                sel = (sel - 1) % len(options)
            elif k in (curses.KEY_DOWN, ord('j')):
                sel = (sel + 1) % len(options)
            elif k in (curses.KEY_ENTER, 10, 13):
                return sel
            elif k == 27:
                return len(options) - 1
            elif ord('1') <= k <= ord('9'):
                n = k - ord('1')
                if n < len(options):
                    return n

    def text_screen(self, title_text: str, lines: List[str], prompt: str = "Pulsa una tecla para continuar..."):
        idx = 0
        while True:
            if not self.resize_check():
                continue
            h, w = self.draw_frame(title_text)
            body_h = h - 5
            self.draw_panel(2, 1, body_h, w - 2, "Texto")
            visible = body_h - 2
            for i in range(visible):
                li = idx + i
                if li >= len(lines):
                    break
                self.put(3 + i, 3, lines[li][: w - 6], PAIR_TEXT)
            self.put(h - 3, 2, prompt[: w - 4], PAIR_DIM)
            self.stdscr.refresh()
            k = self.stdscr.getch()
            if k in (curses.KEY_DOWN, ord('j')) and idx + visible < len(lines):
                idx += 1
            elif k in (curses.KEY_UP, ord('k')) and idx > 0:
                idx -= 1
            elif k in (curses.KEY_ENTER, 10, 13, 27, ord(' ')):
                return

    def prompt_text(self, title_text: str, prompt: str) -> str:
        curses.curs_set(1)
        buf = ""
        while True:
            if not self.resize_check():
                continue
            h, w = self.draw_frame(title_text)
            self.draw_panel(4, 2, 5, w - 4, "Entrada")
            self.put(5, 4, prompt[: w - 8], PAIR_ACCENT)
            self.put(6, 4, (buf + "█")[: w - 8], PAIR_TEXT)
            self.put(h - 3, 2, "Enter confirmar  Backspace borrar  Esc cancelar", PAIR_DIM)
            self.stdscr.refresh()
            k = self.stdscr.getch()
            if k in (curses.KEY_ENTER, 10, 13):
                if buf.strip():
                    curses.curs_set(0)
                    return buf.strip()
            elif k in (27,):
                curses.curs_set(0)
                return buf.strip() or "Héroe"
            elif k in (curses.KEY_BACKSPACE, 127, 8):
                buf = buf[:-1]
            elif 32 <= k <= 126 and len(buf) < 24:
                buf += chr(k)
        curses.curs_set(0)


# =============================
# GAME
# =============================

class Game:
    def __init__(self, ui: CursesUI):
        self.ui = ui
        self.player: Optional[Player] = None
        self.zone_id = "pueblo"
        self.zones = build_zones()
        self.missions = build_missions()
        self.running = True

    @property
    def zone(self) -> Zone:
        return self.zones[self.zone_id]

    def apply_zone_theme(self):
        self.ui.apply_theme(self.zone)

    def info_lines(self) -> List[str]:
        p = self.player
        if not p:
            return []
        return [
            f"{p.name} el {p.archetype}  Nv.{p.level}",
            f"HP {p.hp}/{p.max_hp}  MP {p.mp}/{p.max_mp}",
            f"XP {p.xp}/{p.xp_to_next}  Oro {p.gold}",
            f"Zona: {self.zone.name}",
            f"Inmersivo: {'ON' if self.ui.immersive else 'OFF'}",
        ]

    def log(self, text: str, kind: str = "text"):
        self.ui.add_msg(text, kind)

    def create_player(self):
        self.ui.apply_theme(self.zones["pueblo"])
        name = self.ui.prompt_text("Crónicas de Bruma", "Nombre de tu héroe:")
        cls = self.ui.menu("Crónicas de Bruma", "Elige tu clase", [
            "Guerrero - resistente y fuerte",
            "Mago - magia y MP alto",
            "Pícaro - equilibrado y letal",
        ], ["Tu clase define tus estadísticas y habilidades iniciales."])
        archetype = ["Guerrero", "Mago", "Pícaro"][cls]
        self.player = Player(name, archetype)
        self.ui.add_msg(f"Bienvenido, {name} el {archetype}.", "good")

    def tutorial(self):
        assert self.player
        lines = []
        for l in TUTORIAL_LINES:
            lines.extend(textwrap.wrap(l, width=72))
            lines.append("")
        self.ui.text_screen("Tutorial - Primera vez en Bruma", lines, "Enter/Espacio para continuar")

    def show_dialogue(self):
        z = self.zone
        lines = textwrap.wrap(z.description, 72) + [""]
        if z.npc_dialogue:
            lines.append("Diálogos:")
            for d in z.npc_dialogue:
                lines.extend(textwrap.wrap(f"- {d}", 72))
                lines.append("")
        else:
            lines.append("No hay nadie con quien hablar aquí.")
        self.ui.text_screen(z.name, lines)

    def random_encounter(self):
        z = self.zone
        if not z.encounter_table:
            return None
        kind = random.choice(z.encounter_table)
        level = max(1, self.player.level + random.randint(-1, z.danger))
        return make_enemy(kind, level=level)

    def combat(self, enemy: Enemy) -> str:
        assert self.player
        p = self.player
        p.status_effects["defending"] = False
        log: List[Tuple[str, str]] = [ (f"¡Aparece {enemy.name}! {enemy.description}", "warn") ]
        while p.is_alive() and enemy.is_alive():
            info = self.info_lines() + [
                f"Enemigo: {enemy.name} Nv.{enemy.level}",
                f"HP enemigo: {enemy.hp}/{enemy.max_hp}  MP: {enemy.mp}/{enemy.max_mp}",
            ]
            # show log tail in info
            info.append("--- Combate ---")
            for t, k in log[-6:]:
                info.extend(textwrap.wrap(t, 72))
            action = self.ui.menu("Combate", f"Luchas contra {enemy.name}", [
                "Atacar", "Habilidad", "Objeto", "Defender", "Huir"
            ], info)
            p_turn = True
            p.status_effects["defending"] = False
            if action == 0:
                dmg = calc_damage(p.attack, enemy.defense, 1.0)
                enemy.hp = max(0, enemy.hp - dmg)
                log.append((f"Atacas y haces {dmg} de daño a {enemy.name}.", "good"))
            elif action == 1:
                ab_opts = [f"{a.name} (MP {a.mp_cost}) - {a.description}" for a in p.abilities] + ["Volver"]
                ai = self.ui.menu("Habilidad", "Elige una habilidad", ab_opts, info)
                if ai == len(ab_opts) - 1:
                    p_turn = False
                else:
                    ab = p.abilities[ai]
                    if p.mp < ab.mp_cost:
                        log.append(("No tienes suficiente MP.", "warn"))
                        p_turn = False
                    else:
                        p.mp -= ab.mp_cost
                        if ab.kind == "damage":
                            dmg = calc_damage(p.attack, enemy.defense, ab.power_multiplier)
                            enemy.hp = max(0, enemy.hp - dmg)
                            log.append((f"Usas {ab.name} y causas {dmg} de daño.", "good"))
                        elif ab.kind == "heal":
                            healed = p.heal(35 + p.level * 4)
                            log.append((f"Usas {ab.name} y recuperas {healed} HP.", "good"))
                        elif ab.kind == "heal_mp":
                            got = p.restore_mp(15 + p.level * 2)
                            log.append((f"Usas {ab.name} y recuperas {got} MP.", "good"))
            elif action == 2:
                pots = [(i, it) for i, it in enumerate(p.inventory) if it.kind == "potion"]
                if not pots:
                    log.append(("No tienes pociones.", "warn"))
                    p_turn = False
                else:
                    opts = [f"{it.name} - {it.description}" for _, it in pots] + ["Volver"]
                    pi = self.ui.menu("Objeto", "Elige un objeto", opts, info)
                    if pi == len(opts) - 1:
                        p_turn = False
                    else:
                        inv_i, it = pots[pi]
                        if it.name == "Éter":
                            got = p.restore_mp(it.power)
                            log.append((f"Usas Éter y recuperas {got} MP.", "good"))
                        else:
                            healed = p.heal(it.power)
                            log.append((f"Usas {it.name} y recuperas {healed} HP.", "good"))
                        p.inventory.pop(inv_i)
            elif action == 3:
                p.status_effects["defending"] = True
                log.append(("Te defiendes. El próximo daño se reduce.", "accent"))
            elif action == 4:
                if enemy.boss:
                    log.append(("No puedes huir de un jefe.", "warn"))
                    p_turn = False
                else:
                    chance = max(0.2, min(0.9, 0.55 + (p.level - enemy.level) * 0.05))
                    if random.random() < chance:
                        self.ui.text_screen("Combate", ["Logras escapar del combate."], "Enter para continuar")
                        return "run"
                    log.append(("Intentas huir, pero el enemigo te bloquea.", "warn"))

            if not enemy.is_alive() or not p_turn:
                pass
            else:
                # enemy turn
                usable = [a for a in enemy.abilities if a.mp_cost <= enemy.mp and a.kind == "damage"]
                use_ab = usable and random.random() < 0.35
                if use_ab:
                    ab = random.choice(usable)
                    enemy.mp -= ab.mp_cost
                    dmg = calc_damage(enemy.attack, p.defense, ab.power_multiplier)
                else:
                    ab = None
                    dmg = calc_damage(enemy.attack, p.defense, 1.0)
                if p.status_effects.get("defending"):
                    dmg = max(1, int(dmg * 0.55))
                p.hp = max(0, p.hp - dmg)
                if ab:
                    log.append((f"{enemy.name} usa {ab.name} y te hace {dmg} de daño.", "bad"))
                else:
                    log.append((f"{enemy.name} te ataca y te hace {dmg} de daño.", "bad"))

        if p.is_alive():
            p.kills[enemy.kind] = p.kills.get(enemy.kind, 0) + 1
            p.gold += enemy.gold_reward
            xp_logs = p.add_xp(enemy.xp_reward)
            result_lines = [f"¡Derrotaste a {enemy.name}!", f"Oro +{enemy.gold_reward}"] + xp_logs
            if enemy.boss:
                p.flags.add(f"boss_defeated:{enemy.kind}")
            self.ui.text_screen("Victoria", result_lines, "Enter para continuar")
            return "win"
        self.ui.text_screen("Derrota", [f"{enemy.name} te ha vencido...", "Despiertas en el pueblo con una penalización."], "Enter para continuar")
        return "lose"

    def handle_defeat(self):
        assert self.player
        p = self.player
        p.hp = max(1, p.max_hp // 2)
        p.mp = max(0, p.max_mp // 2)
        p.gold = max(0, p.gold - 10)
        self.zone_id = "pueblo"
        self.apply_zone_theme()

    def travel(self):
        z = self.zone
        names = [self.zones[zid].name for zid in z.connections]
        idx = self.ui.menu("Viajar", "Elige destino", names + ["Cancelar"], self.info_lines())
        if idx == len(names):
            return
        self.zone_id = z.connections[idx]
        self.apply_zone_theme()
        self.show_dialogue()
        if self.zone.danger > 0 and random.random() < 0.45:
            enemy = self.random_encounter()
            if enemy:
                res = self.combat(enemy)
                if res == "lose":
                    self.handle_defeat()
                elif res == "win":
                    self.check_mission_auto()

    def explore(self):
        if self.zone.danger <= 0:
            self.ui.text_screen("Explorar", ["Este lugar es seguro. Habla con NPCs o revisa misiones."], "Enter")
            return
        roll = random.random()
        if roll < 0.65:
            enemy = self.random_encounter()
            if enemy:
                res = self.combat(enemy)
                if res == "lose":
                    self.handle_defeat()
                elif res == "win":
                    self.check_mission_auto()
        elif roll < 0.85:
            gold = random.randint(5, 15) * self.zone.danger
            self.player.gold += gold
            self.ui.text_screen("Explorar", [f"Encuentras una bolsa con {gold} oro."], "Enter")
        else:
            healed = self.player.heal(random.randint(5, 12))
            self.ui.text_screen("Explorar", [f"Encuentras un lugar tranquilo y recuperas {healed} HP."], "Enter")

    def check_mission_auto(self):
        for m in self.missions.values():
            if can_turn_in(self.player, m):
                self.ui.add_msg(f"Misión lista para entregar: {m.name}", "warn")

    def missions_menu(self):
        assert self.player
        visible = [self.missions[mid] for mid in self.zone.mission_ids if is_mission_visible(self.player, mid)]
        if not visible and not self.zone.npc_dialogue:
            self.ui.text_screen("Misiones / NPC", ["No hay misiones ni NPCs aquí."], "Enter")
            return
        # show dialogues first
        if self.zone.npc_dialogue:
            dlines = []
            for d in self.zone.npc_dialogue:
                dlines.extend(textwrap.wrap(f"- {d}", 72))
                dlines.append("")
            self.ui.text_screen("Diálogos", dlines, "Enter para ver misiones")
        if not visible:
            return
        while True:
            opts = []
            for m in visible:
                cur, tot, done = mission_progress(self.player, m)
                status = "COMPLETADA" if m.id in self.player.missions_completed else ("LISTA" if done else f"{cur}/{tot}")
                opts.append(f"{m.name} [{status}]")
            opts.append("Volver")
            idx = self.ui.menu("Misiones", "Selecciona una misión", opts, self.info_lines())
            if idx == len(opts) - 1:
                return
            m = visible[idx]
            cur, tot, done = mission_progress(self.player, m)
            lines = textwrap.wrap(m.description, 72) + [
                "", f"Objetivo: {m.objective_text} ({cur}/{tot})",
                f"Recompensa: {m.reward_xp} XP, {m.reward_gold} oro",
            ]
            if m.reward_items:
                lines.append("Objetos: " + ", ".join(i.name for i in m.reward_items))
            if can_turn_in(self.player, m):
                lines.append("")
                lines.append("¡Puedes entregarla ahora!")
                self.ui.text_screen(m.name, lines, "Enter para elegir acción")
                ai = self.ui.menu(m.name, "Misión completada", ["Entregar misión", "Más tarde"], self.info_lines())
                if ai == 0:
                    self.turn_in(m)
            else:
                self.ui.text_screen(m.name, lines)

    def turn_in(self, mission: Mission):
        p = self.player
        p.missions_completed.add(mission.id)
        p.gold += mission.reward_gold
        lines = [f"Entregaste: {mission.name}", f"Oro +{mission.reward_gold}"]
        for item in mission.reward_items:
            p.inventory.append(item)
            lines.append(f"Recibes: {item.name}")
            if item.kind == "weapon" and item.power:
                p.attack += item.power
                lines.append(f"ATK +{item.power}")
        lines.extend(p.add_xp(mission.reward_xp))
        if mission.unlock_flag:
            p.flags.add(mission.unlock_flag)
            lines.append(f"Desbloqueado: {mission.unlock_flag.replace('_', ' ')}")
        self.ui.text_screen("Misión entregada", lines, "Enter")

    def shop_menu(self):
        if not self.zone.shop:
            self.ui.text_screen("Tienda", ["No hay tienda aquí."], "Enter")
            return
        while True:
            opts = [f"{it.name} - {it.value} oro" for it in SHOP_ITEMS] + ["Salir"]
            idx = self.ui.menu("Tienda", f"Oro: {self.player.gold}", opts, self.info_lines())
            if idx == len(opts) - 1:
                return
            it = SHOP_ITEMS[idx]
            if self.player.gold < it.value:
                self.ui.text_screen("Tienda", ["No tienes suficiente oro."], "Enter")
                continue
            self.player.gold -= it.value
            self.player.inventory.append(Item(it.name, it.kind, it.description, it.value, it.power))
            self.ui.text_screen("Tienda", [f"Compraste {it.name}."], "Enter")

    def rest(self):
        if self.zone_id != "pueblo":
            self.ui.text_screen("Posada", ["Solo puedes descansar en el pueblo."], "Enter")
            return
        if self.player.gold < 10:
            self.ui.text_screen("Posada", ["Necesitas 10 oro para descansar."], "Enter")
            return
        self.player.gold -= 10
        self.player.hp = self.player.max_hp
        self.player.mp = self.player.max_mp
        self.ui.text_screen("Posada", ["Descansas. HP y MP restaurados por 10 oro."], "Enter")

    def status_menu(self):
        p = self.player
        lines = [
            f"Nombre: {p.name}", f"Clase: {p.archetype}", f"Nivel: {p.level}",
            f"HP: {p.hp}/{p.max_hp}", f"MP: {p.mp}/{p.max_mp}",
            f"XP: {p.xp}/{p.xp_to_next}", f"Oro: {p.gold}",
            f"ATK: {p.attack}  DEF: {p.defense}", f"Zona: {self.zone.name}",
            "", "Habilidades:"
        ]
        for a in p.abilities:
            lines.append(f"- {a.name} (MP {a.mp_cost}): {a.description}")
        lines.append("")
        lines.append("Inventario:")
        if not p.inventory:
            lines.append("- Vacío")
        else:
            for it in p.inventory:
                lines.append(f"- {it.name}: {it.description}")
        lines.append("")
        lines.append("Bajas:")
        if not p.kills:
            lines.append("- Ninguna")
        else:
            for k, v in p.kills.items():
                lines.append(f"- {k}: {v}")
        self.ui.text_screen("Estado", lines)

    def use_item(self):
        p = self.player
        pots = [(i, it) for i, it in enumerate(p.inventory) if it.kind == "potion"]
        if not pots:
            self.ui.text_screen("Objetos", ["No tienes pociones."], "Enter")
            return
        opts = [f"{it.name} - {it.description}" for _, it in pots] + ["Cancelar"]
        idx = self.ui.menu("Objetos", "Usar fuera de combate", opts, self.info_lines())
        if idx == len(opts) - 1:
            return
        inv_i, it = pots[idx]
        if it.name == "Éter":
            got = p.restore_mp(it.power)
            msg = f"Recuperas {got} MP."
        else:
            healed = p.heal(it.power)
            msg = f"Recuperas {healed} HP."
        p.inventory.pop(inv_i)
        self.ui.text_screen("Objetos", [f"Usaste {it.name}.", msg], "Enter")

    def boss_menu(self):
        z = self.zone
        if not z.boss_kind:
            self.ui.text_screen("Jefe", ["No hay jefe en esta zona."], "Enter")
            return
        if z.boss_kind == "goblin_jefe" and "m_goblins" not in self.player.missions_completed:
            self.ui.text_screen("Jefe", ["Necesitas completar 'Limpieza en la cueva' primero."], "Enter")
            return
        if z.boss_kind == "dragon_anciano" and "m_jefe_goblin" not in self.player.missions_completed:
            self.ui.text_screen("Jefe", ["Derrota al Jefe Goblin primero."], "Enter")
            return
        if z.boss_kind in self.player.kills:
            self.ui.text_screen("Jefe", ["Ya derrotaste a este jefe."], "Enter")
            return
        idx = self.ui.menu("Jefe de zona", f"Desafiar a {z.boss_kind.replace('_',' ').title()}?", ["Enfrentar", "Retroceder"], self.info_lines())
        if idx != 0:
            return
        enemy = make_enemy(z.boss_kind, level=max(1, self.player.level + 1), boss=True)
        res = self.combat(enemy)
        if res == "lose":
            self.handle_defeat()
        elif res == "win":
            self.check_mission_auto()
            if "dragon_derrotado" in self.player.flags:
                self.victory()

    def victory(self):
        lines = [
            f"{self.player.name}, has derrotado al Dragón anciano y salvado Bruma.",
            "Los aldeanos celebran tu nombre. Tu leyenda apenas comienza.",
            "", f"Oro final: {self.player.gold}",
            f"Misiones completadas: {len(self.player.missions_completed)}/{len(self.missions)}",
        ]
        self.ui.text_screen("¡VICTORIA!", lines, "Enter para seguir jugando")

    def toggle_immersive(self):
        self.ui.immersive = not self.ui.immersive
        self.apply_zone_theme()
        state = "activado" if self.ui.immersive else "desactivado"
        self.ui.text_screen("Modo inmersivo", [f"Modo inmersivo {state}.", "Los colores cambian según la zona cuando está activo."], "Enter")

    def main_menu(self):
        assert self.player
        self.apply_zone_theme()
        opts = ["Explorar zona", "Viajar", "Ver estado", "Misiones / NPC", "Usar objeto"]
        acts = ["explore", "travel", "status", "missions", "item"]
        if self.zone_id == "pueblo":
            opts.append("Descansar en posada (10 oro)"); acts.append("rest")
        if self.zone.shop:
            opts.append("Tienda"); acts.append("shop")
        if self.zone.boss_kind and self.zone.boss_kind not in self.player.kills:
            opts.append("Desafiar jefe de zona"); acts.append("boss")
        opts.append(f"Modo inmersivo: {'ON' if self.ui.immersive else 'OFF'}"); acts.append("immersive")
        opts.append("Salir"); acts.append("quit")
        idx = self.ui.menu("Crónicas de Bruma", f"Zona: {self.zone.name}", opts, self.info_lines())
        action = acts[idx]
        if action == "explore":
            self.explore()
        elif action == "travel":
            self.travel()
        elif action == "status":
            self.status_menu()
        elif action == "missions":
            self.missions_menu()
        elif action == "item":
            self.use_item()
        elif action == "rest":
            self.rest()
        elif action == "shop":
            self.shop_menu()
        elif action == "boss":
            self.boss_menu()
        elif action == "immersive":
            self.toggle_immersive()
        elif action == "quit":
            self.running = False

    def run(self):
        self.create_player()
        self.tutorial()
        self.apply_zone_theme()
        self.show_dialogue()
        while self.running and self.player:
            self.main_menu()
        self.ui.text_screen("Salir", ["Gracias por jugar Crónicas de Bruma. ¡Hasta la próxima aventura!"], "Enter para salir")


def main(stdscr):
    ui = CursesUI(stdscr)
    game = Game(ui)
    game.run()


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
    except curses.error as e:
        print(f"Error de curses: {e}")
        print("En Windows instala: pip install windows-curses")
