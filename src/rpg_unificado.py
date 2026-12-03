#!/usr/bin/env python3
"""
Crónicas de Bruma - RPG de terminal (versión unificada).
Todo el juego en un solo archivo, con tutorial para la primera vez que entras.
"""

from __future__ import annotations

import os
import random
import sys
import textwrap
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional


# =============================
# UI
# =============================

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


USE_COLOR = sys.stdout.isatty() and os.environ.get("TERM", "") != "dumb"


def c(text: str, color: str) -> str:
    if not USE_COLOR:
        return text
    return f"{color}{text}{Color.RESET}"


def clear() -> None:
    os.system("clear" if os.name != "nt" else "cls")


def pause(msg: str = "Pulsa Enter para continuar...") -> None:
    try:
        input(c(msg, Color.DIM))
    except EOFError:
        pass


def slow_print(text: str, delay: float = 0.01) -> None:
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write("\n")
    sys.stdout.flush()


def line(char: str = "-", width: int = 60) -> str:
    return char * width


def title(text: str) -> None:
    bar_line = line("=", 60)
    print(c(bar_line, Color.CYAN))
    print(c(text.center(60), Color.BOLD + Color.BRIGHT_CYAN))
    print(c(bar_line, Color.CYAN))


def subtitle(text: str) -> None:
    print(c(f"\n-- {text} --", Color.BRIGHT_YELLOW))


def wrap(text: str, width: int = 58) -> str:
    return "\n".join(textwrap.wrap(text, width=width))


def prompt_choice(options, prompt: str = "Elige una opción") -> int:
    for i, opt in enumerate(options, 1):
        print(f"  {c(str(i), Color.BRIGHT_GREEN)}. {opt}")
    while True:
        try:
            raw = input(c(f"{prompt}: ", Color.BOLD)).strip()
        except EOFError:
            return len(options) - 1
        if raw.isdigit():
            idx = int(raw) - 1
            if 0 <= idx < len(options):
                return idx
        print(c(f"Ingresa un número entre 1 y {len(options)}.", Color.RED))


def prompt_text(prompt: str) -> str:
    while True:
        try:
            value = input(c(f"{prompt}: ", Color.BOLD)).strip()
        except EOFError:
            return "Héroe"
        if value:
            return value
        print(c("No puede estar vacío.", Color.RED))


def bar(current: int, maximum: int, width: int = 20, fill_color: str = Color.GREEN) -> str:
    maximum = max(1, maximum)
    ratio = max(0.0, min(1.0, current / maximum))
    filled = int(round(width * ratio))
    empty = width - filled
    return c("█" * filled, fill_color) + c("░" * empty, Color.DIM)


# =============================
# ENTIDADES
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

    def copy(self) -> "Enemy":
        return Enemy(
            name=self.name,
            level=self.level,
            max_hp=self.max_hp,
            hp=self.max_hp,
            max_mp=self.max_mp,
            mp=self.max_mp,
            attack=self.attack,
            defense=self.defense,
            xp_reward=self.xp_reward,
            gold_reward=self.gold_reward,
            kind=self.kind,
            abilities=list(self.abilities),
            description=self.description,
            boss=self.boss,
        )


class Player:
    def __init__(self, name: str, archetype: str):
        self.name = name
        self.archetype = archetype
        self.level = 1
        self.xp = 0
        self.xp_to_next = 100
        self.gold = 30
        self.inventory: List[Item] = [
            Item("Poción pequeña", "potion", "Restaura 35 HP.", value=15, power=35),
            Item("Poción pequeña", "potion", "Restaura 35 HP.", value=15, power=35),
        ]
        self.abilities: List[Ability] = []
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
        self._setup_abilities()

    def _setup_abilities(self) -> None:
        common = [Ability("Golpe fuerte", "Un ataque físico potente.", 5, 1.6, "damage")]
        specific = {
            "Guerrero": [
                Ability("Embestida", "Carga brutal que ignora parte de la defensa.", 8, 1.9, "damage"),
                Ability("Grito de guerra", "Te inspiras y recuperas algo de MP.", 0, 0.5, "heal_mp"),
            ],
            "Mago": [
                Ability("Bola de fuego", "Daño mágico abrasador.", 12, 2.1, "damage"),
                Ability("Curación", "Recupera vida con magia.", 10, 0.0, "heal"),
            ],
            "Pícaro": [
                Ability("Puñalada", "Ataque preciso con gran multiplicador.", 8, 2.0, "damage"),
                Ability("Bomba de humo", "Reduce el peligro y recupera un poco de HP.", 6, 0.0, "heal"),
            ],
        }
        self.abilities = common + specific[self.archetype]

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
        atk_gain = 3
        def_gain = 2
        self.max_hp += hp_gain
        self.max_mp += mp_gain
        self.attack += atk_gain
        self.defense += def_gain
        self.hp = self.max_hp
        self.mp = self.max_mp
        return [
            f"¡Subes a nivel {self.level}!",
            f"Estadísticas: +{hp_gain} HP, +{mp_gain} MP, +{atk_gain} ATK, +{def_gain} DEF.",
            "Tu HP y MP se han restaurado.",
        ]

    def add_item(self, item: Item) -> None:
        self.inventory.append(item)

    def remove_item(self, index: int) -> Item:
        return self.inventory.pop(index)

    def damage_roll(self, multiplier: float = 1.0) -> int:
        base = self.attack * multiplier
        variance = random.uniform(0.85, 1.15)
        return max(1, int(base * variance))

    def record_kill(self, enemy_kind: str) -> None:
        self.kills[enemy_kind] = self.kills.get(enemy_kind, 0) + 1


def format_stats(entity) -> str:
    hp_color = Color.GREEN if entity.hp > entity.max_hp * 0.35 else Color.RED
    hp = f"HP {entity.hp}/{entity.max_hp} [{bar(entity.hp, entity.max_hp, fill_color=hp_color)}]"
    mp = f"MP {entity.mp}/{entity.max_mp} [{bar(entity.mp, entity.max_mp, fill_color=Color.BLUE)}]"
    return f"{c(entity.name, Color.BOLD)} Nv.{entity.level} | {hp} | {mp}"


def make_enemy(kind: str, level: int = 1, boss: bool = False) -> Enemy:
    templates = {
        "goblin": {
            "name": "Goblin",
            "hp": 45, "mp": 10, "atk": 10, "def": 3, "xp": 30, "gold": 12,
            "desc": "Pequeño, rápido y malhumorado.",
            "abilities": [Ability("Cuchillazo sucio", "Un ataque rápido.", 3, 1.3, "damage")],
        },
        "goblin_jefe": {
            "name": "Jefe Goblin",
            "hp": 90, "mp": 20, "atk": 14, "def": 5, "xp": 80, "gold": 45,
            "desc": "El goblin más grande y feo de la cueva.",
            "abilities": [Ability("Golpe de garrote", "Aplasta con su garrote.", 5, 1.6, "damage")],
        },
        "lobo": {
            "name": "Lobo salvaje",
            "hp": 55, "mp": 8, "atk": 12, "def": 4, "xp": 35, "gold": 10,
            "desc": "Sus colmillos buscan tu garganta.",
            "abilities": [Ability("Mordisco", "Muerde con ferocidad.", 2, 1.4, "damage")],
        },
        "bandido": {
            "name": "Bandido",
            "hp": 65, "mp": 15, "atk": 13, "def": 5, "xp": 45, "gold": 25,
            "desc": "Quiere tu oro, o tu vida.",
            "abilities": [Ability("Ataque artero", "Golpea donde más duele.", 4, 1.5, "damage")],
        },
        "esqueleto": {
            "name": "Esqueleto",
            "hp": 70, "mp": 12, "atk": 14, "def": 6, "xp": 55, "gold": 20,
            "desc": "Huesos animados por magia oscura.",
            "abilities": [Ability("Hueso afilado", "Lanza un fragmento óseo.", 3, 1.4, "damage")],
        },
        "dragon_joven": {
            "name": "Dragón joven",
            "hp": 140, "mp": 40, "atk": 20, "def": 10, "xp": 180, "gold": 120,
            "desc": "Sus escamas brillan como brasas.",
            "abilities": [
                Ability("Aliento de fuego", "Llamas que envuelven todo.", 10, 1.8, "damage"),
                Ability("Garra dragón", "Un zarpazo devastador.", 5, 1.5, "damage"),
            ],
        },
        "dragon_anciano": {
            "name": "Dragón anciano",
            "hp": 220, "mp": 60, "atk": 28, "def": 14, "xp": 400, "gold": 300,
            "desc": "El terror antiguo de las montañas.",
            "abilities": [
                Ability("Aliento infernal", "Fuego antiguo y despiadado.", 12, 2.0, "damage"),
                Ability("Golpe de cola", "Sacude el suelo con su cola.", 8, 1.7, "damage"),
            ],
        },
    }
    t = templates[kind]
    scale = 1 + (level - 1) * 0.18
    hp = int(t["hp"] * scale)
    mp = int(t["mp"] * scale)
    atk = int(t["atk"] * scale)
    deff = int(t["def"] * scale)
    xp = int(t["xp"] * scale * (1.5 if boss else 1.0))
    gold = int(t["gold"] * scale * (1.5 if boss else 1.0))
    name = t["name"] + (" [JEFE]" if boss and not t["name"].startswith("Jefe") else "")
    return Enemy(
        name=name,
        level=level,
        max_hp=hp,
        hp=hp,
        max_mp=mp,
        mp=mp,
        attack=atk,
        defense=deff,
        xp_reward=xp,
        gold_reward=gold,
        kind=kind,
        abilities=list(t["abilities"]),
        description=t["desc"],
        boss=boss or kind in {"goblin_jefe", "dragon_anciano"},
    )


# =============================
# MUNDO Y MISIONES
# =============================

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


MISSIONS: Dict[str, Mission] = {
    "m_goblins": Mission(
        id="m_goblins",
        name="Limpieza en la cueva",
        description="Los goblins han estado robando provisiones del pueblo.",
        objective_text="Derrota 3 goblins.",
        goal={"kill:goblin": 3},
        reward_xp=120,
        reward_gold=60,
        reward_items=[Item("Poción media", "potion", "Restaura 60 HP.", value=30, power=60)],
        unlock_flag="cueva_segura",
    ),
    "m_jefe_goblin": Mission(
        id="m_jefe_goblin",
        name="El rey de la basura",
        description="El jefe goblin dirige las incursiones desde el fondo de la cueva.",
        objective_text="Derrota al Jefe Goblin.",
        goal={"kill:goblin_jefe": 1},
        reward_xp=180,
        reward_gold=100,
        reward_items=[Item("Espada afilada", "weapon", "Una espada mejorada. (+3 ATK)", value=80, power=3)],
        unlock_flag="jefe_goblin_muerto",
    ),
    "m_dragon": Mission(
        id="m_dragon",
        name="Fuego en la montaña",
        description="Un dragón anciano amenaza las tierras desde la cima.",
        objective_text="Derrota al Dragón anciano.",
        goal={"kill:dragon_anciano": 1},
        reward_xp=500,
        reward_gold=350,
        reward_items=[Item("Amuleto del héroe", "quest", "Prueba de tu victoria sobre el dragón.", value=0, power=0)],
        unlock_flag="dragon_derrotado",
    ),
}


ZONES: Dict[str, Zone] = {
    "pueblo": Zone(
        id="pueblo",
        name="Pueblo de Bruma",
        description="Un pequeño pueblo rodeado de bosques. La gente vive con miedo de los monstruos.",
        connections=["bosque", "tienda"],
        danger=0,
        encounter_table=[],
        mission_ids=["m_goblins", "m_jefe_goblin", "m_dragon"],
        npc_dialogue=[
            "Anciana: 'Viajero, los goblins salen de la cueva del bosque. Ten cuidado.'",
            "Herrero: 'Si sobrevives, vuelve. Puedo mejorar tu equipo... cuando tenga material.'",
            "Niño: 'Dicen que en la montaña vive un dragón. ¡Yo quiero verlo! Bueno... desde lejos.'",
        ],
        shop=True,
    ),
    "tienda": Zone(
        id="tienda",
        name="Tienda de la Alquimista",
        description="Frascos burbujeantes y hierbas secas llenan el lugar.",
        connections=["pueblo"],
        danger=0,
        encounter_table=[],
        shop=True,
    ),
    "bosque": Zone(
        id="bosque",
        name="Bosque Susurrante",
        description="Árboles altos ocultan el sol. Se oyen pasos entre los arbustos.",
        connections=["pueblo", "cueva", "camino"],
        danger=1,
        encounter_table=["lobo", "goblin", "bandido"],
    ),
    "cueva": Zone(
        id="cueva",
        name="Cueva de los Goblins",
        description="Huele a humedad y a goblin. Las antorchas improvisadas iluminan túneles estrechos.",
        connections=["bosque"],
        danger=2,
        encounter_table=["goblin", "goblin", "esqueleto"],
        boss_kind="goblin_jefe",
    ),
    "camino": Zone(
        id="camino",
        name="Camino de la Montaña",
        description="El viento se vuelve frío. A lo lejos, la cima humea.",
        connections=["bosque", "montana"],
        danger=2,
        encounter_table=["bandido", "esqueleto", "lobo"],
    ),
    "montana": Zone(
        id="montana",
        name="Cima del Dragón",
        description="Rocas ennegrecidas y huesos antiguos. El aire vibra con un rugido profundo.",
        connections=["camino"],
        danger=3,
        encounter_table=["esqueleto", "dragon_joven"],
        boss_kind="dragon_anciano",
    ),
}


def get_zone(zone_id: str) -> Zone:
    return ZONES[zone_id]


def random_encounter(zone: Zone, player_level: int):
    if not zone.encounter_table:
        return None
    kind = random.choice(zone.encounter_table)
    level = max(1, player_level + random.randint(-1, zone.danger))
    return make_enemy(kind, level=level)


def mission_progress(player, mission: Mission) -> tuple[int, int, bool]:
    done = True
    current_total = 0
    goal_total = 0
    for key, target in mission.goal.items():
        goal_total += target
        if key.startswith("kill:"):
            kind = key.split(":", 1)[1]
            current = min(player.kills.get(kind, 0), target)
        elif key.startswith("flag:"):
            flag = key.split(":", 1)[1]
            current = 1 if flag in player.flags else 0
        else:
            current = 0
        current_total += current
        if current < target:
            done = False
    return current_total, goal_total, done


def can_turn_in(player, mission: Mission) -> bool:
    _, _, done = mission_progress(player, mission)
    return done and mission.id not in player.missions_completed


def is_mission_visible(player, mission_id: str) -> bool:
    if mission_id == "m_goblins":
        return True
    if mission_id == "m_jefe_goblin":
        return "m_goblins" in player.missions_completed or player.kills.get("goblin", 0) >= 1
    if mission_id == "m_dragon":
        return "m_jefe_goblin" in player.missions_completed
    return True


# =============================
# COMBATE
# =============================

def calc_damage(attacker_atk: int, defender_def: int, multiplier: float = 1.0) -> int:
    base = attacker_atk * multiplier - defender_def * 0.5
    base = max(1, base)
    variance = random.uniform(0.85, 1.15)
    return max(1, int(base * variance))


def enemy_turn(player: Player, enemy: Enemy) -> list[str]:
    logs = []
    if not enemy.is_alive():
        return logs

    usable = [a for a in enemy.abilities if a.mp_cost <= enemy.mp and a.kind == "damage"]
    use_ability = usable and random.random() < 0.35
    if use_ability:
        ability = random.choice(usable)
        enemy.mp -= ability.mp_cost
        dmg = calc_damage(enemy.attack, player.defense, ability.power_multiplier)
        if player.status_effects.get("defending"):
            dmg = max(1, int(dmg * 0.55))
        player.hp -= dmg
        logs.append(c(f"{enemy.name} usa {ability.name} y te hace {dmg} de daño.", Color.RED))
    else:
        dmg = calc_damage(enemy.attack, player.defense, 1.0)
        if player.status_effects.get("defending"):
            dmg = max(1, int(dmg * 0.55))
        player.hp -= dmg
        logs.append(c(f"{enemy.name} te ataca y te hace {dmg} de daño.", Color.RED))

    if player.hp < 0:
        player.hp = 0
    return logs


def player_attack(player: Player, enemy: Enemy) -> list[str]:
    dmg = calc_damage(player.attack, enemy.defense, 1.0)
    enemy.hp -= dmg
    if enemy.hp < 0:
        enemy.hp = 0
    return [c(f"Atacas a {enemy.name} y le haces {dmg} de daño.", Color.GREEN)]


def player_ability(player: Player, enemy: Enemy) -> list[str]:
    if not player.abilities:
        return [c("No tienes habilidades.", Color.YELLOW)]
    opts = []
    for a in player.abilities:
        label = f"{a.name} (MP {a.mp_cost}) - {a.description}"
        opts.append(label)
    opts.append("Volver")
    idx = prompt_choice(opts, "Elige habilidad")
    if idx == len(opts) - 1:
        return ["BACK"]
    ability = player.abilities[idx]
    if player.mp < ability.mp_cost:
        return [c("No tienes suficiente MP.", Color.YELLOW), "BACK"]

    player.mp -= ability.mp_cost
    logs = []
    if ability.kind == "damage":
        dmg = calc_damage(player.attack, enemy.defense, ability.power_multiplier)
        enemy.hp -= dmg
        if enemy.hp < 0:
            enemy.hp = 0
        logs.append(c(f"Usas {ability.name} y causas {dmg} de daño a {enemy.name}.", Color.BRIGHT_GREEN))
    elif ability.kind == "heal":
        healed = player.heal(35 + player.level * 4)
        logs.append(c(f"Usas {ability.name} y recuperas {healed} HP.", Color.BRIGHT_CYAN))
    elif ability.kind == "heal_mp":
        healed = player.restore_mp(15 + player.level * 2)
        logs.append(c(f"Usas {ability.name} y recuperas {healed} MP.", Color.BRIGHT_CYAN))
    else:
        logs.append(c("La habilidad no tuvo efecto.", Color.YELLOW))
    return logs


def player_item(player: Player) -> list[str]:
    potions = [(i, item) for i, item in enumerate(player.inventory) if item.kind == "potion"]
    if not potions:
        return [c("No tienes pociones.", Color.YELLOW), "BACK"]
    opts = [f"{item.name} - {item.description}" for _, item in potions]
    opts.append("Volver")
    idx = prompt_choice(opts, "Elige poción")
    if idx == len(opts) - 1:
        return ["BACK"]
    inv_index, item = potions[idx]
    if item.name == "Éter":
        restored = player.restore_mp(item.power)
        player.remove_item(inv_index)
        return [c(f"Usas {item.name} y recuperas {restored} MP.", Color.BRIGHT_CYAN)]
    healed = player.heal(item.power)
    player.remove_item(inv_index)
    return [c(f"Usas {item.name} y recuperas {healed} HP.", Color.BRIGHT_CYAN)]


def combat(player: Player, enemy: Enemy) -> str:
    subtitle(f"¡Combate! {enemy.name}")
    print(c(enemy.description, Color.DIM))
    player.status_effects["defending"] = False

    while player.is_alive() and enemy.is_alive():
        print()
        print(format_stats(player))
        enemy_hp_color = Color.MAGENTA if enemy.boss else Color.RED
        print(
            f"{c(enemy.name, Color.BOLD)} Nv.{enemy.level} | HP {enemy.hp}/{enemy.max_hp} "
            f"[{bar(enemy.hp, enemy.max_hp, fill_color=enemy_hp_color)}]"
        )
        print(c("-" * 50, Color.DIM))
        action = prompt_choice(["Atacar", "Habilidad", "Objeto", "Defender", "Huir"], "Acción")

        logs = []
        player_turn_consumed = True
        player.status_effects["defending"] = False

        if action == 0:
            logs.extend(player_attack(player, enemy))
        elif action == 1:
            result = player_ability(player, enemy)
            if "BACK" in result:
                player_turn_consumed = False
                logs.extend([r for r in result if r != "BACK"])
            else:
                logs.extend(result)
        elif action == 2:
            result = player_item(player)
            if "BACK" in result:
                player_turn_consumed = False
                logs.extend([r for r in result if r != "BACK"])
            else:
                logs.extend(result)
        elif action == 3:
            player.status_effects["defending"] = True
            logs.append(c("Te preparas para defender. El próximo daño recibido se reduce.", Color.BLUE))
        elif action == 4:
            if enemy.boss:
                logs.append(c("No puedes huir de un jefe.", Color.YELLOW))
                player_turn_consumed = False
            else:
                chance = 0.55 + (player.level - enemy.level) * 0.05
                chance = max(0.2, min(0.9, chance))
                if random.random() < chance:
                    print(c("Logras escapar del combate.", Color.YELLOW))
                    return "run"
                logs.append(c("Intentas huir, pero el enemigo te bloquea.", Color.YELLOW))

        for msg in logs:
            print(msg)

        if not enemy.is_alive():
            break
        if not player_turn_consumed:
            continue

        enemy_logs = enemy_turn(player, enemy)
        for msg in enemy_logs:
            print(msg)

    if player.is_alive() and not enemy.is_alive():
        print(c(f"\n¡Has derrotado a {enemy.name}!", Color.BRIGHT_GREEN))
        player.record_kill(enemy.kind)
        player.gold += enemy.gold_reward
        print(c(f"Obtienes {enemy.gold_reward} oro.", Color.YELLOW))
        for msg in player.add_xp(enemy.xp_reward):
            print(c(msg, Color.CYAN))
        if enemy.boss:
            player.flags.add(f"boss_defeated:{enemy.kind}")
        return "win"

    print(c("\nHas caído en combate...", Color.BRIGHT_RED))
    return "lose"


# =============================
# JUEGO
# =============================

SHOP_ITEMS = [
    Item("Poción pequeña", "potion", "Restaura 35 HP.", value=15, power=35),
    Item("Poción media", "potion", "Restaura 60 HP.", value=30, power=60),
    Item("Éter", "potion", "Restaura 25 MP.", value=25, power=25),
]


class Game:
    def __init__(self):
        self.player: Player | None = None
        self.zone_id = "pueblo"
        self.running = True

    def create_player(self) -> None:
        clear()
        title("Crónicas de Bruma")
        print(wrap("La tierra de Bruma está amenazada por goblins, bandidos y un dragón anciano. Tu aventura comienza ahora."))
        print()
        name = prompt_text("Nombre de tu héroe")
        archetype = ["Guerrero", "Mago", "Pícaro"][prompt_choice(
            ["Guerrero - resistente y fuerte", "Mago - magia y MP alto", "Pícaro - equilibrado y letal"],
            "Elige tu clase",
        )]
        self.player = Player(name, archetype)
        print(c(f"\nBienvenido, {self.player.name} el {self.player.archetype}.", Color.BRIGHT_GREEN))
        pause()

    @property
    def zone(self):
        return get_zone(self.zone_id)

    def tutorial(self) -> None:
        """Tutorial para la primera vez que entras al juego."""
        assert self.player
        clear()
        title("Tutorial - Tu primera aventura")
        lines = [
            f"Bienvenido a Bruma, {self.player.name}. Antes de partir, escucha estos consejos:",
            "1. Tienes que revisar 'Misiones / NPC' en el pueblo para aceptar y entender tus objetivos.",
            "2. Tienes que usar 'Explorar zona' en zonas peligrosas para buscar enemigos, oro o momentos de descanso.",
            "3. Tienes que usar 'Viajar' cuando quieras moverte a otra zona conectada del mapa.",
            "4. Tienes que entrar en combate con cuidado: puedes Atacar, usar Habilidades, Objetos, Defender o Huir.",
            "5. Tienes que vigilar tu HP y MP; si tu HP llega a 0, caerás y despertarás en el pueblo.",
            "6. Tienes que ganar combates para obtener XP y oro; al juntar suficiente XP subirás de nivel.",
            "7. Tienes que visitar la Tienda o la Posada en el pueblo para comprar pociones o recuperarte.",
            "8. Tienes que derrotar jefes cuando estés listo para avanzar en la historia.",
            "9. Tu primer objetivo es ir al Bosque Susurrante y derrotar goblins para la misión inicial.",
        ]
        for l in lines:
            print(c("- " + wrap(l), Color.WHITE))
            time.sleep(0.05)
        print()
        print(c("Consejo: empieza por 'Misiones / NPC' y luego viaja al Bosque.", Color.BRIGHT_YELLOW))
        pause("Pulsa Enter para comenzar tu aventura...")

    def show_intro_dialogue(self) -> None:
        clear()
        title(self.zone.name)
        print(wrap(self.zone.description))
        if self.zone.npc_dialogue:
            subtitle("Diálogos")
            for d in self.zone.npc_dialogue:
                print(f"- {wrap(d)}")
        pause()

    def travel(self) -> None:
        z = self.zone
        options = [get_zone(zid).name for zid in z.connections]
        options.append("Cancelar")
        idx = prompt_choice(options, "Viajar a")
        if idx == len(options) - 1:
            return
        self.zone_id = z.connections[idx]
        clear()
        title(self.zone.name)
        print(wrap(self.zone.description))
        if self.zone.danger > 0 and random.random() < 0.45:
            print(c("\n¡Un enemigo aparece en el camino!", Color.RED))
            pause()
            self.trigger_encounter()
        else:
            pause()

    def trigger_encounter(self, forced_kind: str | None = None, boss: bool = False) -> None:
        assert self.player
        if forced_kind:
            enemy = make_enemy(forced_kind, level=max(1, self.player.level + (1 if boss else 0)), boss=boss)
        else:
            enemy = random_encounter(self.zone, self.player.level)
            if enemy is None:
                return
        result = combat(self.player, enemy)
        if result == "lose":
            self.handle_defeat()
        elif result == "win":
            self.check_mission_turnins(auto_notify=True)
            pause()

    def handle_defeat(self) -> None:
        assert self.player
        print()
        print(c("Despiertas en el pueblo, atendido por los aldeanos...", Color.YELLOW))
        self.player.hp = max(1, self.player.max_hp // 2)
        self.player.mp = max(0, self.player.max_mp // 2)
        self.player.gold = max(0, self.player.gold - 10)
        self.zone_id = "pueblo"
        print(c("Pierdes 10 oro y recuperas parte de tu energía.", Color.DIM))
        pause()

    def rest(self) -> None:
        assert self.player
        if self.zone_id != "pueblo":
            print(c("Solo puedes descansar con seguridad en el pueblo.", Color.YELLOW))
            pause()
            return
        cost = 10
        if self.player.gold < cost:
            print(c("No tienes suficiente oro para descansar en la posada (10 oro).", Color.RED))
            pause()
            return
        self.player.gold -= cost
        self.player.hp = self.player.max_hp
        self.player.mp = self.player.max_mp
        print(c("Descansas en la posada. HP y MP restaurados por 10 oro.", Color.GREEN))
        pause()

    def show_status(self) -> None:
        assert self.player
        clear()
        title("Estado del héroe")
        print(format_stats(self.player))
        print(f"Oro: {c(str(self.player.gold), Color.YELLOW)}")
        print(f"XP: {self.player.xp}/{self.player.xp_to_next}")
        print(f"Clase: {self.player.archetype}")
        print(f"ATK: {self.player.attack}  DEF: {self.player.defense}")
        print(f"Zona: {self.zone.name}")
        subtitle("Habilidades")
        for a in self.player.abilities:
            print(f"- {a.name} (MP {a.mp_cost}): {a.description}")
        subtitle("Inventario")
        if not self.player.inventory:
            print("- Vacío")
        else:
            for item in self.player.inventory:
                print(f"- {item.name}: {item.description}")
        subtitle("Bajas")
        if not self.player.kills:
            print("- Ninguna todavía")
        else:
            for k, v in self.player.kills.items():
                print(f"- {k}: {v}")
        pause()

    def use_item_menu(self) -> None:
        assert self.player
        potions = [(i, item) for i, item in enumerate(self.player.inventory) if item.kind == "potion"]
        if not potions:
            print(c("No tienes objetos utilizables fuera de combate.", Color.YELLOW))
            pause()
            return
        opts = [f"{item.name} - {item.description}" for _, item in potions]
        opts.append("Cancelar")
        idx = prompt_choice(opts, "Usar objeto")
        if idx == len(opts) - 1:
            return
        inv_idx, item = potions[idx]
        if item.name == "Éter":
            restored = self.player.restore_mp(item.power)
            self.player.remove_item(inv_idx)
            print(c(f"Usas {item.name} y recuperas {restored} MP.", Color.BRIGHT_CYAN))
        else:
            healed = self.player.heal(item.power)
            self.player.remove_item(inv_idx)
            print(c(f"Usas {item.name} y recuperas {healed} HP.", Color.BRIGHT_CYAN))
        pause()

    def missions_menu(self) -> None:
        assert self.player
        clear()
        title("Misiones y NPC")
        if self.zone.npc_dialogue:
            subtitle("Diálogos")
            for d in self.zone.npc_dialogue:
                print(f"- {wrap(d)}")
        visible = [MISSIONS[mid] for mid in self.zone.mission_ids if is_mission_visible(self.player, mid)]
        if not visible:
            print(c("\nNo hay misiones disponibles aquí.", Color.DIM))
            pause()
            return
        subtitle("Misiones")
        for m in visible:
            cur, total, done = mission_progress(self.player, m)
            status = "COMPLETADA" if m.id in self.player.missions_completed else ("LISTA PARA ENTREGAR" if done else "EN PROGRESO")
            color = Color.GREEN if status != "EN PROGRESO" else Color.YELLOW
            print(c(f"\n{m.name} [{status}]", color))
            print(wrap(m.description))
            print(f"Objetivo: {m.objective_text} ({cur}/{total})")
            print(f"Recompensa: {m.reward_xp} XP, {m.reward_gold} oro")
            if m.reward_items:
                print("Objetos: " + ", ".join(i.name for i in m.reward_items))
            if can_turn_in(self.player, m):
                choice = prompt_choice(["Entregar misión", "Dejar para luego"], "Acción")
                if choice == 0:
                    self.turn_in_mission(m)
        pause()

    def turn_in_mission(self, mission) -> None:
        assert self.player
        self.player.missions_completed.add(mission.id)
        self.player.gold += mission.reward_gold
        print(c(f"\nEntregas '{mission.name}'.", Color.BRIGHT_GREEN))
        print(c(f"Recibes {mission.reward_gold} oro.", Color.YELLOW))
        for item in mission.reward_items:
            self.player.add_item(item)
            print(c(f"Recibes objeto: {item.name}.", Color.CYAN))
            if item.kind == "weapon" and item.power:
                self.player.attack += item.power
                print(c(f"Tu ataque aumenta en {item.power}.", Color.CYAN))
        for msg in self.player.add_xp(mission.reward_xp):
            print(c(msg, Color.CYAN))
        if mission.unlock_flag:
            self.player.flags.add(mission.unlock_flag)
            print(c(f"Se ha desbloqueado: {mission.unlock_flag.replace('_', ' ')}.", Color.MAGENTA))

    def check_mission_turnins(self, auto_notify: bool = False) -> None:
        assert self.player
        for m in MISSIONS.values():
            if can_turn_in(self.player, m):
                if auto_notify:
                    print(c(f"¡Misión lista para entregar: {m.name}! Abre Misiones / NPC para reclamarla.", Color.BRIGHT_YELLOW))

    def shop_menu(self) -> None:
        assert self.player
        if not self.zone.shop:
            print(c("No hay tienda aquí.", Color.YELLOW))
            pause()
            return
        while True:
            clear()
            title("Tienda")
            print(f"Oro: {c(str(self.player.gold), Color.YELLOW)}")
            opts = [f"{it.name} - {it.value} oro ({it.description})" for it in SHOP_ITEMS]
            opts.append("Salir")
            idx = prompt_choice(opts, "Comprar")
            if idx == len(opts) - 1:
                return
            item = SHOP_ITEMS[idx]
            if self.player.gold < item.value:
                print(c("No tienes suficiente oro.", Color.RED))
                pause()
                continue
            self.player.gold -= item.value
            self.player.add_item(Item(item.name, item.kind, item.description, item.value, item.power))
            print(c(f"Compraste {item.name}.", Color.GREEN))
            pause()

    def explore(self) -> None:
        assert self.player
        if self.zone.danger <= 0:
            print(c("Este lugar es seguro. Habla con la gente o revisa misiones.", Color.YELLOW))
            pause()
            return
        roll = random.random()
        if roll < 0.65:
            self.trigger_encounter()
        elif roll < 0.85:
            gold = random.randint(5, 15) * self.zone.danger
            self.player.gold += gold
            print(c(f"Exploras la zona y encuentras una bolsa con {gold} oro.", Color.YELLOW))
            pause()
        else:
            heal = random.randint(5, 12)
            healed = self.player.heal(heal)
            print(c(f"Encuentras un lugar tranquilo y recuperas {healed} HP.", Color.GREEN))
            pause()

    def boss_menu(self) -> None:
        assert self.player
        z = self.zone
        if not z.boss_kind:
            print(c("No hay jefe en esta zona.", Color.YELLOW))
            pause()
            return
        if z.boss_kind == "goblin_jefe" and "m_goblins" not in self.player.missions_completed:
            print(c("Necesitas completar 'Limpieza en la cueva' antes de desafiar al jefe goblin.", Color.YELLOW))
            pause()
            return
        if z.boss_kind == "dragon_anciano" and "m_jefe_goblin" not in self.player.missions_completed:
            print(c("No estás listo. Derrota al Jefe Goblin primero.", Color.YELLOW))
            pause()
            return
        if z.boss_kind in self.player.kills:
            print(c("Ya derrotaste a este jefe. La zona está más tranquila.", Color.GREEN))
            pause()
            return
        print(c(f"Ante ti se alza el desafío: {z.boss_kind.replace('_', ' ').title()}.", Color.MAGENTA))
        confirm = prompt_choice(["Enfrentar jefe", "Retroceder"], "¿Qué haces?")
        if confirm == 0:
            self.trigger_encounter(forced_kind=z.boss_kind, boss=True)
            if self.player.is_alive() and "dragon_derrotado" in self.player.flags:
                self.victory()

    def victory(self) -> None:
        assert self.player
        clear()
        title("¡VICTORIA!")
        print(c(f"{self.player.name}, has derrotado al Dragón anciano y salvado Bruma.", Color.BRIGHT_GREEN))
        print(wrap("Los aldeanos celebran tu nombre. Tu leyenda apenas comienza."))
        print()
        print(format_stats(self.player))
        print(f"Oro final: {self.player.gold}")
        print(f"Misiones completadas: {len(self.player.missions_completed)}/{len(MISSIONS)}")
        pause("Pulsa Enter para volver al juego...")

    def main_menu(self) -> None:
        assert self.player
        clear()
        title("Crónicas de Bruma")
        print(format_stats(self.player))
        print(f"Oro: {c(str(self.player.gold), Color.YELLOW)} | XP: {self.player.xp}/{self.player.xp_to_next} | Zona: {c(self.zone.name, Color.CYAN)}")
        print(c(line("-", 60), Color.DIM))
        filtered = []
        actions = []
        filtered.append("Explorar zona"); actions.append("explore")
        filtered.append("Viajar"); actions.append("travel")
        filtered.append("Ver estado"); actions.append("status")
        filtered.append("Misiones / NPC"); actions.append("missions")
        filtered.append("Usar objeto"); actions.append("item")
        if self.zone_id == "pueblo":
            filtered.append("Descansar en posada (10 oro)"); actions.append("rest")
        if self.zone.shop:
            filtered.append("Tienda"); actions.append("shop")
        if self.zone.boss_kind and self.zone.boss_kind not in self.player.kills:
            filtered.append("Desafiar jefe de zona"); actions.append("boss")
        filtered.append("Salir"); actions.append("quit")

        idx = prompt_choice(filtered, "¿Qué quieres hacer?")
        action = actions[idx]
        if action == "explore":
            self.explore()
        elif action == "travel":
            self.travel()
        elif action == "status":
            self.show_status()
        elif action == "missions":
            self.missions_menu()
        elif action == "item":
            self.use_item_menu()
        elif action == "rest":
            self.rest()
        elif action == "shop":
            self.shop_menu()
        elif action == "boss":
            self.boss_menu()
        elif action == "quit":
            self.running = False

    def run(self) -> None:
        self.create_player()
        self.tutorial()  # Tutorial la primera vez que entras
        self.show_intro_dialogue()
        while self.running:
            if not self.player:
                break
            self.main_menu()
        clear()
        print(c("Gracias por jugar Crónicas de Bruma. ¡Hasta la próxima aventura!", Color.BRIGHT_CYAN))


def main() -> None:
    try:
        Game().run()
    except KeyboardInterrupt:
        print("\n\nSaliendo del juego. ¡Hasta pronto!")


if __name__ == "__main__":
    main()
