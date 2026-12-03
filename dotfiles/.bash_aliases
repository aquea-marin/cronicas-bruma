# ~/.bash_aliases - Productividad para Pop!_OS / Ubuntu (bash)
# Cargado por ~/.bashrc si existe este archivo.

# --- Navegación ---
alias ..='cd ..'
alias ...='cd ../..'
alias ....='cd ../../..'
alias .....='cd ../../../..'
alias -- -='cd -'
alias ~='cd ~'

# --- Listado (ls) ---
alias ls='ls --color=auto --group-directories-first'
alias ll='ls -alhF --color=auto --group-directories-first'
alias la='ls -A --color=auto --group-directories-first'
alias l='ls -CF --color=auto'
alias lt='ls -alhF --sort=time --color=auto'
alias lsize='ls -alhF --sort=size --color=auto'

# --- Seguridad / comodidad ---
alias cp='cp -iv'
alias mv='mv -iv'
alias rm='rm -I --preserve-root'
alias mkdir='mkdir -pv'

# --- Grep con color ---
alias grep='grep --color=auto'
alias fgrep='fgrep --color=auto'
alias egrep='egrep --color=auto'

# --- Git ---
alias g='git'
alias gs='git status -sb'
alias ga='git add'
alias gaa='git add -A'
alias gc='git commit'
alias gcm='git commit -m'
alias gca='git commit --amend'
alias gp='git push'
alias gpl='git pull --rebase'
alias gl='git log --oneline --graph --decorate --all -20'
alias gd='git diff'
alias gds='git diff --staged'
alias gb='git branch'
alias gco='git checkout'
alias gsw='git switch'
alias gst='git stash'
alias gstp='git stash pop'

# --- Sistema / apt (Pop!_OS/Ubuntu) ---
alias upd='sudo apt update'
alias upg='sudo apt update && sudo apt upgrade -y'
alias install='sudo apt install'
alias remove='sudo apt remove'
alias search='apt search'
alias autoremove='sudo apt autoremove -y && sudo apt autoclean'
alias myip='hostname -I | awk "{print \$1}"'
alias pubip='curl -fsS ifconfig.me || curl -fsS icanhazip.com'
alias ports='ss -tulanp'
alias psg='ps aux | grep -v grep | grep -i'
alias mem='free -h'
alias disk='df -hT'
alias topmem='ps aux --sort=-%mem | head -15'
alias topcpu='ps aux --sort=-%cpu | head -15'

# --- Utilidades ---
alias c='clear'
alias h='history'
alias hg='history | grep'
alias j='jobs -l'
alias path='echo -e ${PATH//:/\\n}'
alias now='date +"%Y-%m-%d %H:%M:%S"'
alias week='date +%V'
alias reload='source ~/.bashrc'
alias please='sudo $(fc -ln -1)'  # re-ejecuta último comando con sudo

# --- Python ---
alias py='python3'
alias venv='python3 -m venv .venv && source .venv/bin/activate'
alias activate='source .venv/bin/activate'

# --- Alertas para comandos largos ---
# Uso: sleep 10; alert
alias alert='notify-send --urgency=normal -i "$([ $? = 0 ] && echo terminal || echo error)" "$(history|tail -n1|sed -e '\''s/^\s*[0-9]\+\s*//;s/[;&|]\s*alert$//'\'')"'

# --- Modern CLI replacements (se activan solo si están instalados) ---
if command -v eza >/dev/null 2>&1; then
  alias ls='eza --icons --group-directories-first'
  alias ll='eza -alh --icons --group-directories-first --git'
  alias la='eza -a --icons --group-directories-first'
  alias lt='eza -alh --icons --sort=modified --reverse'
  alias tree='eza --tree --icons'
fi

if command -v bat >/dev/null 2>&1; then
  alias cat='bat --paging=never'
  alias bathelp='bat --plain --language=help'
  help() { "$@" --help 2>&1 | bathelp; }
fi
if command -v batcat >/dev/null 2>&1 && ! command -v bat >/dev/null 2>&1; then
  alias bat='batcat'
  alias cat='batcat --paging=never'
fi

if command -v rg >/dev/null 2>&1; then
  alias grep='rg'
fi

if command -v fd >/dev/null 2>&1; then
  alias find='fd'
fi
if command -v fdfind >/dev/null 2>&1 && ! command -v fd >/dev/null 2>&1; then
  alias fd='fdfind'
fi

if command -v zoxide >/dev/null 2>&1; then
  eval "$(zoxide init bash)"
fi

if command -v fzf >/dev/null 2>&1; then
  export FZF_DEFAULT_OPTS='--height 40% --layout=reverse --border'
  if command -v fd >/dev/null 2>&1; then
    export FZF_DEFAULT_COMMAND='fd --type f --hidden --follow --exclude .git'
  elif command -v fdfind >/dev/null 2>&1; then
    export FZF_DEFAULT_COMMAND='fdfind --type f --hidden --follow --exclude .git'
  fi
fi

if command -v starship >/dev/null 2>&1; then
  eval "$(starship init bash)"
fi
