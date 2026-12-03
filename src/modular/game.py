#!/usr/bin/env python3
"""Lógica principal del juego RPG de terminal."""

from __future__ import annotations

import random

from combat import combat
from entities import Item, Player, make_enemy
from ui import Color, c, clear, format_stats, line, pause, prompt_choice, prompt_text, subtitle, title, wrap
from world import MISSIONS, ZONES, can_turn_in, get_zone, is_mission_visible, mission_progress, random_encounter


SHOP_ITEMS = [
    Item("Poción pequeña", "potion", "Restaura 35 HP.", value=15, power=35),
    Item("Poción media", "potion", "Restaura 60 HP.", value=30, power=60),
    Item("Éter", "potion", "Restaura 25 MP.", value=25, power=25),  # handled specially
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
        archetype = ["Guerrero", "Mago", "Pícaro"][prompt_choice(["Guerrero - resistente y fuerte", "Mago - magia y MP alto", "Pícaro - equilibrado y letal"], "Elige tu clase")]
        self.player = Player(name, archetype)
        print(c(f"\nBienvenido, {self.player.name} el {self.player.archetype}.", Color.BRIGHT_GREEN))
        pause()

    @property
    def zone(self):
        return get_zone(self.zone_id)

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
        # chance of encounter on entering dangerous zone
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
            # copy item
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
        # allow continue playing

    def main_menu(self) -> None:
        assert self.player
        clear()
        title("Crónicas de Bruma")
        print(format_stats(self.player))
        print(f"Oro: {c(str(self.player.gold), Color.YELLOW)} | XP: {self.player.xp}/{self.player.xp_to_next} | Zona: {c(self.zone.name, Color.CYAN)}")
        print(c(line("-", 60), Color.DIM))
        options = [
            "Explorar zona",
            "Viajar",
            "Ver estado",
            "Misiones / NPC",
            "Usar objeto",
            "Descansar en posada",
            "Tienda",
            "Desafiar jefe de zona",
            "Guardar y salir" if False else "Salir",
        ]
        # filter irrelevant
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
        self.show_intro_dialogue()
        while self.running and self.player and self.player.is_alive() or self.running:
            if not self.player:
                break
            # player can be alive; defeat handler resets. 
            self.main_menu()
        clear()
        print(c("Gracias por jugar Crónicas de Bruma. ¡Hasta la próxima aventura!", Color.BRIGHT_CYAN))
