# Keep user-installed command-line tools available after system and NVM tools.
PATH=$(printf '%s' "$PATH" | awk -v local="$HOME/.local/bin" -F: 'BEGIN { OFS=":" } { for (i=1; i<=NF; i++) if ($i != local) { printf "%s%s", sep, $i; sep=OFS } }')
PATH="${PATH:+$PATH:}$HOME/.local/bin"
export PATH

# Keep OpenClaw CLI runs aligned with the managed gateway on this host.
export NODE_COMPILE_CACHE=/var/tmp/openclaw-compile-cache
export OPENCLAW_NO_RESPAWN=1

if [ -n "${BASH_VERSION:-}" ] && [ -f "$HOME/.bashrc" ]; then
    . "$HOME/.bashrc"
fi
