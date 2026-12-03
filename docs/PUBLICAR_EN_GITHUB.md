# Publicar en GitHub

Esta guía explica cómo subir el proyecto a GitHub.

## Opción A: Interfaz web (simple)

1. Crea una cuenta en https://github.com/signup.
2. Crea un nuevo repositorio vacío (sin README inicial, para evitar conflictos).
3. En tu máquina:

```bash
cd /home/sysadmin/prog/cronicas-bruma
git init
git add .
git commit -m "Initial commit: Crónicas de Bruma RPG"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/cronicas-bruma.git
git push -u origin main
```

GitHub te pedirá autenticación (token personal o login en navegador, según configuración).

## Opción B: GitHub CLI (gh)

Si tienes `gh` instalado:

```bash
gh auth login
cd /home/sysadmin/prog/cronicas-bruma
git init
git add .
git commit -m "Initial commit: Crónicas de Bruma RPG"
gh repo create cronicas-bruma --public --source=. --remote=origin --push
```

## Configurar Git (si hace falta)

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu@email@example.com"
```

## Qué incluir / qué no incluir

Incluido por `.gitignore`:
- `.venv/`, `__pycache__/`, `.pyc`, logs, configs de editor.

No subas secretos (tokens, contraseñas, `.env`).

## Recomendaciones para el repo

- Añade descripción: "RPG de terminal en Python con combate, misiones, XP y modo curses inmersivo".
- Topics: `python`, `rpg`, `terminal-game`, `curses`, `linux`, `windows`, `macos`.
- Activa Issues para recibir feedback.
- Añade capturas/GIFs en el README (puedes usar `asciinema`).

## Nota importante sobre cuentas inventadas

No puedo crear cuentas reales de GitHub/correo por ti. Debes crear la cuenta tú mismo en el servicio oficial. Para pruebas locales, puedes usar este repo con Git local sin publicar, o usar una cuenta personal/de prueba que controles.
