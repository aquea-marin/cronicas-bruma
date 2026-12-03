#!/usr/bin/env python3
"""Mundo, zonas, misiones y diálogos."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from entities import Item, make_enemy


@dataclass
class Mission:
    id: str
    name: str
    description: str
    objective_text: str
    goal: Dict[str, int]  # e.g. {"kill:goblin": 3} or {"flag:rescued": 1}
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
