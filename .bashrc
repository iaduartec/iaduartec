# Keep OpenClaw CLI runs aligned with the managed gateway on this host.
export NODE_COMPILE_CACHE=/var/tmp/openclaw-compile-cache
export OPENCLAW_NO_RESPAWN=1

export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"

# NVM
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
[ -s "$NVM_DIR/bash_completion" ] && . "$NVM_DIR/bash_completion"

# Use the selected nvm default in new interactive shells.
nvm use --silent default >/dev/null

# ASTRA CODEX
alias astra='/home/ubuntu/astra'
alias astra-audit='/home/ubuntu/astra-audit'
alias astra-migrate='/home/ubuntu/astra-migrate'
alias astra-repos='/home/ubuntu/.astra/scan-repos.sh'

# OpenClaw Completion
[ -f '/home/ubuntu/.openclaw/completions/openclaw.bash' ] && source '/home/ubuntu/.openclaw/completions/openclaw.bash'

# usage-manager opencode quota wrapper
opencode() {
  if [ "$1" = "quota" ]; then
    ~/.local/bin/usage-manager "$@"
  else
    command opencode "$@"
  fi
}

# Keep user-local tools after NVM but ahead of system tools.
PATH=$(printf '%s' "$PATH" | awk -v local="$HOME/.local/bin" -F: 'BEGIN { OFS=":" } { for (i=1; i<=NF; i++) if ($i != local) { printf "%s%s", sep, $i; sep=OFS } }')
path_entries=()
IFS=: read -r -a path_entries <<< "$PATH"
real_npm_dir=""
for path_entry in "${path_entries[@]}"; do
  [ -n "$path_entry" ] || path_entry=.
  if [ -x "$path_entry/npm" ] && [ "$(readlink -f -- "$path_entry/npm" 2>/dev/null)" != "$(readlink -f -- "$HOME/.local/bin/npm" 2>/dev/null)" ]; then
    real_npm_dir="$path_entry"
    break
  fi
done
new_path=""
local_path_added=0
for path_entry in "${path_entries[@]}"; do
  [ -n "$new_path" ] && new_path+=":"
  new_path+="$path_entry"
  if [ "$local_path_added" -eq 0 ] && [ "$path_entry" = "$real_npm_dir" ]; then
    new_path+=":$HOME/.local/bin"
    local_path_added=1
  fi
done
[ "$local_path_added" -eq 1 ] || new_path="${new_path:+$new_path:}$HOME/.local/bin"
PATH="$new_path"
export PATH

# pnpm
export PNPM_HOME="/home/ubuntu/.local/share/pnpm"
case ":$PATH:" in
  ":$PNPM_HOME/bin:"*) ;;
  *) export PATH="$PNPM_HOME/bin:$PATH" ;;
esac
# pnpm end

# codex via pnpm
export PNPM_HOME="${PNPM_HOME:-/home/ubuntu/.local/share/pnpm}"
case ":$PATH:" in
  *":$PNPM_HOME/bin:"*) ;;
  *) export PATH="$PNPM_HOME/bin:$PATH" ;;
esac

codex() {
  if [ "$1" = "update" ]; then
    shift
    pnpm add -g @openai/codex@latest --config.minimum-release-age=0 "$@" && command codex --version
  else
    command codex "$@"
  fi
}

# allow global use of pnpm-installed SDKs from /home/ubuntu
export NODE_PATH="/home/ubuntu/node_modules${NODE_PATH:+:$NODE_PATH}"
export PATH="/home/student_01_7c9be0de109d/.local/bin:$PATH"
alias update-all='sudo apt update && sudo apt full-upgrade && sudo apt autoremove && sudo apt autoclean'
