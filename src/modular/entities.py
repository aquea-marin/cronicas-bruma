#!/usr/bin/env python3
"""Entidades del juego: jugador y enemigos."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import List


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
    kind: str = "damage"  # damage, heal, buff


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

    def potions(self) -> List[Item]:
        return [i for i in self.inventory if i.kind == "potion"]

    def damage_roll(self, multiplier: float = 1.0) -> int:
        base = self.attack * multiplier
        variance = random.uniform(0.85, 1.15)
        return max(1, int(base * variance))

    def record_kill(self, enemy_kind: str) -> None:
        self.kills[enemy_kind] = self.kills.get(enemy_kind, 0) + 1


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
