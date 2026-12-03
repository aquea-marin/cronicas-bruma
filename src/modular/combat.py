#!/usr/bin/env python3
"""Sistema de combate por turnos."""

from __future__ import annotations

import random

from entities import Enemy, Player
from ui import Color, bar, c, format_stats, prompt_choice, subtitle


def calc_damage(attacker_atk: int, defender_def: int, multiplier: float = 1.0) -> int:
    base = attacker_atk * multiplier - defender_def * 0.5
    base = max(1, base)
    variance = random.uniform(0.85, 1.15)
    return max(1, int(base * variance))


def enemy_turn(player: Player, enemy: Enemy) -> list[str]:
    logs = []
    if not enemy.is_alive():
        return logs

    # choose ability if possible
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
    """Ejecuta combate. Retorna 'win', 'lose', 'run'."""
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
        print(c(line := "-" * 50, Color.DIM))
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
