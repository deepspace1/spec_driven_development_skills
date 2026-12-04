#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_SKILLS_DIR="$SCRIPT_DIR/skills"

usage() {
  cat <<EOF
Install Spec-Driven Coding Skills so you can reuse them across projects.

Usage:
  ./install.sh --antigravity              Install globally to ~/.gemini/config/skills/
  ./install.sh --claude                   Install globally to ~/.claude/skills/
  ./install.sh --both                     Install globally for both Antigravity and Claude Code
  ./install.sh --project /path/to/repo    Install into a specific repo (.agents/skills/)
  ./install.sh --help                     Show this help message
EOF
}

copy_skills() {
  local dest_dir="$1"
  mkdir -p "$dest_dir"
  for skill_path in "$SOURCE_SKILLS_DIR"/*; do
    if [[ -d "$skill_path" ]]; then
      local skill_name
      skill_name="$(basename "$skill_path")"
      rm -rf "$dest_dir/$skill_name"
      cp -r "$skill_path" "$dest_dir/$skill_name"
      echo "Installed skill: $skill_name -> $dest_dir/$skill_name"
    fi
  done
}

if [[ $# -eq 0 ]]; then
  usage
  exit 1
fi

case "$1" in
  --antigravity)
    copy_skills "$HOME/.gemini/config/skills"
    ;;
  --claude)
    copy_skills "$HOME/.claude/skills"
    ;;
  --both)
    copy_skills "$HOME/.gemini/config/skills"
    copy_skills "$HOME/.claude/skills"
    ;;
  --project)
    if [[ -z "${2:-}" ]]; then
      echo "Error: Please provide a project directory path." >&2
      exit 1
    fi
    copy_skills "$2/.agents/skills"
    ;;
  --help|-h)
    usage
    ;;
  *)
    echo "Unknown option: $1" >&2
    usage
    exit 1
    ;;
esac
