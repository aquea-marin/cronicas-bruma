# Cómo lo hice - Crónicas de Bruma

Este documento explica el proceso usado para construir el proyecto.

## 1. Objetivo

Crear un RPG ejecutable en terminal con:
- Diálogos, combate por turnos, misiones, objetivos.
- Sistema de XP y niveles.
- Zonas, enemigos (goblins, dragones, etc.).
- Versión Python ejecutable en Linux.
- Versión unificada con tutorial.
- Versión más compatible multiplataforma y decorada con `curses`, con modo inmersivo por escenario.

## 2. Estructura inicial

Primero creé una versión modular en `prog/`:

- `ui.py`: utilidades de terminal (colores, barras, menús, prompts).
- `entities.py`: `Item`, `Ability`, `Enemy`, `Player`, `make_enemy`.
- `world.py`: `Zone`, `Mission`, `ZONES`, `MISSIONS`, progresión de misiones.
- `combat.py`: cálculo de daño, turnos, acciones de combate.
- `game.py`: bucle principal, viaje, explorar, tienda, posada, jefes.
- `main.py`: punto de entrada.

Motivo: separar responsabilidades facilita depurar y extender.

## 3. Diseño del juego

### Modelo de datos
- **Player**: stats, XP, nivel, inventario, habilidades, flags, kills.
- **Enemy**: stats escalados por nivel, recompensas, habilidades.
- **Mission**: objetivo tipo `kill:<kind>` o `flag:<flag>`, recompensas.
- **Zone**: conexiones, peligro, tabla de encuentros, jefe, diálogos, tienda.

### Bucle principal
1. Mostrar estado y zona.
2. El jugador elige acción.
3. Ejecutar acción (explorar, viajar, misiones, tienda, combate).
4. Verificar derrota/victoria/entrega de misiones.

### Combate
- Turnos alternados.
- Daño = ataque * multiplicador - defensa * 0.5, con variación aleatoria.
- Defender reduce daño recibido el siguiente turno.
- Huir no permitido contra jefes.

### XP y niveles
- Al ganar combate: oro + XP.
- Si XP >= umbral: `level_up()`, suben stats, se restaura HP/MP, sube el umbral.

## 4. Versión unificada

Se creó `rpg_unificado.py` combinando todos los módulos en un solo archivo. Ventajas:
- Fácil de compartir/ejecutar.
- Útil para alumnos que quieren leer todo en orden.

Se agregó `tutorial()` con instrucciones "Tienes que..." en la primera entrada.

## 5. Versión curses (compatible y decorada)

Se creó `rpg_curses.py` con:
- **curses** para UI: paneles, bordes, menús con flechas, colores.
- **Modo inmersivo**: cambia paleta por zona (bosque verde, cueva amarilla, montaña roja, etc.).
- **Fallback/compatibilidad**: Python estándar en Linux/macOS; en Windows requiere `windows-curses`.

Decisiones:
- Mantener la lógica del juego similar a la versión unificada.
- Usar renderizado por pantalla completa y menús seleccionables.
- Manejar tamaño mínimo de terminal.

## 6. Empaquetado del repositorio

Se organizó como repo publicable:
- `src/` para código.
- `assets/` para logo/banner SVG.
- `docs/` para guías.
- `scripts/` + wrappers `install.sh/install.bat` para instalación "un click".
- `.gitignore`, `LICENSE`, `requirements.txt`, `README.md`.

## 7. Validación

Comandos usados:

```bash
python3 -m py_compile prog/*.py
python3 -m py_compile src/rpg_unificado.py src/rpg_curses.py src/modular/*.py
bash -n install.sh scripts/*.sh
./install.sh --dry-run  # en dotfiles
```

También se hicieron smoke tests importando módulos y creando `Player`/`Enemy` para verificar que la lógica base carga sin errores.

## 8. Limitaciones y mejoras futuras

- No hay guardado de partida (se puede agregar JSON).
- Balanceo de combate básico.
- Curses depende del tamaño de terminal; podría agregarse modo texto fallback automático.
- Se podrían agregar tests unitarios (`pytest`) para combate/misiones.
- Empaquetar con `pip install -e .` o `pyinstaller` para ejecutable nativo.
