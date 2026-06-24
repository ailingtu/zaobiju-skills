#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Each skill is self-contained (it vendors the shared client into its own
# scripts/ dir), so only the skill directories need to be installed.
SKILLS=("inventory" "customers")

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

say()    { printf "%b\n" "$*"; }
ok()     { say "${GREEN}[OK]${NC} $*"; }
warn()   { say "${YELLOW}[WARN]${NC} $*"; }
err()    { say "${RED}[ERR]${NC} $*"; }

check_python() {
  local py
  py=$(command -v python3 || command -v python || true)
  if [[ -z "$py" ]]; then
    err "Python 3.9+ is required but not found."
    return 1
  fi
  local ver
  ver=$("$py" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
  if ! "$py" -c "import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)"; then
    err "Python 3.9+ required, found $ver"
    return 1
  fi
  ok "Python $ver detected"
}

check_api_key() {
  if [[ -n "${ZAOBIJU_API_KEY:-}" ]]; then
    ok "ZAOBIJU_API_KEY is set"
  else
    warn "ZAOBIJU_API_KEY is not set. Set it in your shell config:"
    say   "  export ZAOBIJU_API_KEY=\"ltzj_xxx\""
    say   "  Generate your key in your Zaobiju backend personal settings."
  fi
}

install_skills() {
  local target_dir="$1"
  local label="$2"
  local method="$3"

  if [[ ! -d "$target_dir" ]]; then
    mkdir -p "$target_dir"
  fi

  for skill in "${SKILLS[@]}"; do
    local src="$REPO_ROOT/$skill"
    local dst="$target_dir/$skill"

    if [[ -L "$dst" || -d "$dst" ]]; then
      say "  skip: $dst already exists"
      continue
    fi

    if [[ "$method" == "symlink" ]]; then
      ln -s "$src" "$dst"
      ok "  linked: $dst -> $src"
    else
      cp -r "$src" "$dst"
      ok "  copied: $dst"
    fi
  done

  ok "$label skills installed to $target_dir"
}

main() {
  say "造币局 Skills Setup"
  say "==================="
  say ""

  check_python
  check_api_key
  say ""

  local installed=0

  # Claude Code
  local cc_dir="${CLAUDE_CODE_SKILLS_DIR:-$HOME/.claude/skills}"
  if [[ -d "$HOME/.claude" ]] || [[ -d "$cc_dir" ]]; then
    say "Installing for Claude Code..."
    install_skills "$cc_dir" "Claude Code" "symlink"
    installed=1
  fi

  # OpenClaw
  local oc_dir="${OPENCLAW_SKILLS_DIR:-$HOME/.openclaw/skills}"
  if [[ -d "$HOME/.openclaw" ]]; then
    say "Installing for OpenClaw..."
    install_skills "$oc_dir" "OpenClaw" "copy"
    installed=1
  fi

  # Codex
  local cx_dir="${CODEX_SKILLS_DIR:-$HOME/.agents/skills}"
  if [[ -d "$HOME/.agents" ]]; then
    say "Installing for Codex..."
    install_skills "$cx_dir" "Codex" "symlink"
    installed=1
  fi

  if [[ $installed -eq 0 ]]; then
    warn "No supported agent platform detected (Claude Code / OpenClaw / Codex)."
    say "Manually install skills with:"
    say "  mkdir -p ~/.claude/skills"
    say "  ln -s $REPO_ROOT/inventory ~/.claude/skills/inventory"
    say "  ln -s $REPO_ROOT/customers ~/.claude/skills/customers"
  fi

  say ""
  say "Done. Start a new Claude Code / OpenClaw session and type / to see installed skills."
}

main
