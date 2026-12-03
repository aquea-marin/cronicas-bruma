# Guía de Python - Aprende programando Crónicas de Bruma

Esta guía usa el juego como ejemplo para aprender Python desde cero-práctico.

## 1. Ejecutar Python

```bash
python3 --version
python3 hola.py
python3 src/rpg_unificado.py
```

Un archivo `.py` es texto con instrucciones que Python ejecuta de arriba a abajo.

## 2. Variables y tipos

```python
nombre = "Aldric"     # str (texto)
nivel = 1             # int (entero)
vida = 120.0          # float (decimal)
vivo = True           # bool (verdadero/falso)
inventario = ["Poción", "Espada"]  # list
```

En el juego: `player.hp`, `player.level`, `player.inventory`.

## 3. Condicionales

```python
if hp <= 0:
    print("Has caído")
elif hp < 30:
    print("Estás en peligro")
else:
    print("Sigues en pie")
```

Se usa para decidir acciones: si el enemigo muere, si puedes huir, si completas una misión.

## 4. Bucles

```python
for item in inventario:
    print(item)

while enemigo.hp > 0 and jugador.hp > 0:
    # turno de combate
    ...
```

El combate usa `while` porque no sabemos cuántos turnos durará.

## 5. Funciones

```python
def calc_damage(atk, deff, mult=1.0):
    base = max(1, atk * mult - deff * 0.5)
    return int(base)
```

Las funciones evitan repetir código. En el juego: `calc_damage`, `mission_progress`, `random_encounter`.

## 6. Estructuras de datos

### Listas
```python
opciones = ["Atacar", "Habilidad", "Objeto"]
```

### Diccionarios
```python
kills = {"goblin": 3, "lobo": 1}
print(kills.get("goblin", 0))
```

### Dataclasses
```python
from dataclasses import dataclass

@dataclass
class Item:
    name: str
    kind: str
    power: int
```

Las dataclasses son ideales para objetos simples como `Item`, `Enemy`, `Mission`.

## 7. Clases y objetos

```python
class Player:
    def __init__(self, name, archetype):
        self.name = name
        self.hp = 100

    def heal(self, amount):
        self.hp += amount
```

`Player` encapsula estado (hp, xp, inventario) y comportamiento (heal, add_xp).

## 8. Módulos y organización

Versión unificada: todo en un archivo, fácil de distribuir.
Versión modular: separa responsabilidades.

```text
ui.py       -> entrada/salida terminal
entities.py -> Player, Enemy, Item
world.py    -> zonas, misiones
combat.py   -> lógica de combate
game.py     -> bucle principal
main.py     -> punto de entrada
```

Importar:

```python
from entities import Player, make_enemy
from combat import combat
```

## 9. Entrada/salida en terminal

```python
name = input("Nombre: ").strip()
print(f"Hola {name}")
```

En el juego usamos menús numéricos para evitar errores de escritura.

## 10. Aleatoriedad

```python
import random
damage = random.randint(5, 10)
enemy_kind = random.choice(["goblin", "lobo"])
```

Da variedad a encuentros y daño.

## 11. Buenas prácticas usadas

- **Nombres claros**: `mission_progress`, `can_turn_in`.
- **Funciones pequeñas**: cada función hace una cosa.
- **Estado en objetos**: `Player` guarda su progreso.
- **Datos separados de lógica**: `MISSIONS`, `ZONES`.
- **Validación de entrada**: `prompt_choice` solo acepta opciones válidas.
- **`if __name__ == "__main__":`**: permite importar sin ejecutar el juego.

## 12. Ejercicios para mejorar el juego

1. Agrega un enemigo nuevo en `make_enemy`.
2. Crea una misión nueva en `MISSIONS`.
3. Añade un objeto "Antídoto" que cure veneno.
4. Implementa guardado/carga con JSON.
5. Agrega un sistema de crítico (10% chance de doble daño).
6. Crea una nueva zona con su jefe.

## 13. Errores comunes

- **IndentationError**: Python usa espacios para bloques.
- **NameError**: variable no definida.
- **TypeError**: mezclar tipos incompatibles.
- **IndexError**: acceder a índice inexistente.
- **ImportError**: ejecutar desde carpeta incorrecta o falta archivo.

## 14. Siguiente paso

Lee `src/rpg_unificado.py` de arriba a abajo: está comentado por secciones. Luego compara con `src/modular/` para ver cómo se divide un proyecto real.
