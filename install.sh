#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_SKILLS_DIR="$SCRIPT_DIR/skills"

USE_ANTIGRAVITY=0
USE_CLAUDE=0
USE_CURSOR=0
USE_CODEX=0
USE_GEMINI=0
PROJECT_PATH=""
LINK_MODE=0
UNINSTALL_MODE=0
DRY_RUN=0
FORCE=0

usage() {
  cat <<EOF
Install Spec-Driven Development skills across AI coding tools.

Usage:
  ./install.sh [OPTIONS]

Targets:
  --antigravity           Install globally to ~/.gemini/config/skills
  --claude                Install globally to ~/.claude/skills
  --cursor                Install globally to ~/.cursor/skills
  --codex                 Install globally to ~/.agents/skills
  --gemini                Install globally to ~/.gemini/skills
  --all                   Install globally to all supported tools above
  --project <path>        Install into a project (<path>/.agents/skills by default,
                          or tool-specific dirs if combined with tool flags)

Modes:
  --link                  Symlink skill folders instead of copying
  --uninstall             Remove only skills from this repo in selected target(s)
  --dry-run               Preview actions without changing files
  --force, -f             Overwrite existing skill directories without prompting
  --help, -h              Show this help message
EOF
}

if [[ $# -eq 0 ]]; then
  usage
  exit 1
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    --antigravity)
      USE_ANTIGRAVITY=1
      shift
      ;;
    --claude)
      USE_CLAUDE=1
      shift
      ;;
    --cursor)
      USE_CURSOR=1
      shift
      ;;
    --codex)
      USE_CODEX=1
      shift
      ;;
    --gemini)
      USE_GEMINI=1
      shift
      ;;
    --both)
      USE_ANTIGRAVITY=1
      USE_CLAUDE=1
      shift
      ;;
    --all)
      USE_ANTIGRAVITY=1
      USE_CLAUDE=1
      USE_CURSOR=1
      USE_CODEX=1
      USE_GEMINI=1
      shift
      ;;
    --project)
      if [[ -z "${2:-}" || "${2:-}" == -* ]]; then
        echo "Error: --project requires a directory path." >&2
        exit 1
      fi
      PROJECT_PATH="$2"
      shift 2
      ;;
    --link)
      LINK_MODE=1
      shift
      ;;
    --uninstall)
      UNINSTALL_MODE=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --force|-f)
      FORCE=1
      shift
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      echo "Error: Unknown option '$1'" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ ! -d "$SOURCE_SKILLS_DIR" ]]; then
  echo "Error: Skills directory not found at $SOURCE_SKILLS_DIR" >&2
  exit 1
fi

declare -a TARGET_DIRS=()

add_target_dir() {
  local dir="$1"
  local existing
  for existing in "${TARGET_DIRS[@]+"${TARGET_DIRS[@]}"}"; do
    if [[ "$existing" == "$dir" ]]; then
      return 0
    fi
  done
  TARGET_DIRS+=("$dir")
}

if [[ -n "$PROJECT_PATH" ]]; then
  # Normalize trailing slash without requiring directory to exist yet
  PROJECT_PATH="${PROJECT_PATH%/}"
  [[ -z "$PROJECT_PATH" ]] && PROJECT_PATH="/"

  if [[ $USE_ANTIGRAVITY -eq 0 && $USE_CLAUDE -eq 0 && $USE_CURSOR -eq 0 && $USE_CODEX -eq 0 && $USE_GEMINI -eq 0 ]]; then
    add_target_dir "$PROJECT_PATH/.agents/skills"
  else
    [[ $USE_ANTIGRAVITY -eq 1 || $USE_CODEX -eq 1 ]] && add_target_dir "$PROJECT_PATH/.agents/skills"
    [[ $USE_CLAUDE -eq 1 ]] && add_target_dir "$PROJECT_PATH/.claude/skills"
    [[ $USE_CURSOR -eq 1 ]] && add_target_dir "$PROJECT_PATH/.cursor/skills"
    [[ $USE_GEMINI -eq 1 ]] && add_target_dir "$PROJECT_PATH/.gemini/skills"
  fi
else
  [[ $USE_ANTIGRAVITY -eq 1 ]] && add_target_dir "$HOME/.gemini/config/skills"
  [[ $USE_CLAUDE -eq 1 ]] && add_target_dir "$HOME/.claude/skills"
  [[ $USE_CURSOR -eq 1 ]] && add_target_dir "$HOME/.cursor/skills"
  [[ $USE_CODEX -eq 1 ]] && add_target_dir "$HOME/.agents/skills"
  [[ $USE_GEMINI -eq 1 ]] && add_target_dir "$HOME/.gemini/skills"
fi

if [[ ${#TARGET_DIRS[@]} -eq 0 ]]; then
  echo "Error: Select at least one target (--antigravity, --claude, --cursor, --codex, --gemini, --all, or --project <path>)." >&2
  exit 1
fi

collect_source_skills() {
  local -a found=()
  local candidate
  for candidate in "$SOURCE_SKILLS_DIR"/*; do
    if [[ -d "$candidate" && -f "$candidate/SKILL.md" ]]; then
      found+=("$candidate")
    fi
  done
  if [[ ${#found[@]} -eq 0 ]]; then
    echo "Error: No valid skills (containing SKILL.md) found in $SOURCE_SKILLS_DIR" >&2
    exit 1
  fi
  printf '%s\n' "${found[@]}"
}

confirm_overwrite() {
  local target_path="$1"
  if [[ $FORCE -eq 1 ]]; then
    return 0
  fi
  if [[ -t 0 ]]; then
    local reply=""
    read -r -p "Target already exists: $target_path. Overwrite? [y/N] " reply
    [[ "$reply" =~ ^[Yy]([Ee][Ss])?$ ]]
    return $?
  fi
  return 1
}

safe_remove_target() {
  local target_path="$1"
  local expected_name="$2"

  if [[ -z "$target_path" || "$target_path" == "/" || "$target_path" == "$HOME" ]]; then
    echo "Error: Refusing unsafe removal path '$target_path'" >&2
    return 1
  fi
  if [[ "$(basename "$target_path")" != "$expected_name" ]]; then
    echo "Error: Path basename mismatch for '$target_path'" >&2
    return 1
  fi

  if [[ -L "$target_path" ]]; then
    rm -f -- "$target_path"
  elif [[ -d "$target_path" ]]; then
    if [[ ! -f "$target_path/SKILL.md" && $FORCE -eq 0 ]]; then
      echo "[SKIP] Refusing to remove non-skill directory without --force: $target_path" >&2
      return 1
    fi
    rm -rf -- "$target_path"
  elif [[ -e "$target_path" ]]; then
    rm -f -- "$target_path"
  fi
}

install_skill() {
  local src_path="$1"
  local dest_dir="$2"
  local skill_name
  skill_name="$(basename "$src_path")"

  if [[ -z "$skill_name" || "$skill_name" == "." || "$skill_name" == ".." || "$skill_name" == *"/"* ]]; then
    echo "Error: Invalid skill folder name '$skill_name'" >&2
    return 1
  fi

  local dest_path="$dest_dir/$skill_name"

  if [[ $LINK_MODE -eq 1 && -L "$dest_path" ]]; then
    local current_link
    current_link="$(readlink "$dest_path" || true)"
    if [[ "$current_link" == "$src_path" ]]; then
      echo "[OK] Already linked: $dest_path -> $src_path"
      return 0
    fi
  fi

  if [[ -e "$dest_path" || -L "$dest_path" ]]; then
    if [[ $DRY_RUN -eq 1 ]]; then
      if [[ $FORCE -eq 1 ]]; then
        echo "[dry-run] Would overwrite existing: $dest_path"
      else
        echo "[dry-run] Would prompt/skip existing (use --force to overwrite): $dest_path"
      fi
      return 0
    fi

    if ! confirm_overwrite "$dest_path"; then
      echo "[SKIP] Already exists (pass --force to overwrite): $dest_path"
      return 0
    fi
  fi

  if [[ $DRY_RUN -eq 1 ]]; then
    if [[ $LINK_MODE -eq 1 ]]; then
      echo "[dry-run] Would link: $dest_path -> $src_path"
    else
      echo "[dry-run] Would copy: $src_path -> $dest_path"
    fi
    return 0
  fi

  mkdir -p -- "$dest_dir"

  if [[ $LINK_MODE -eq 1 ]]; then
    if [[ -e "$dest_path" || -L "$dest_path" ]]; then
      safe_remove_target "$dest_path" "$skill_name"
    fi
    ln -s -- "$src_path" "$dest_path"
    echo "Linked skill: $skill_name -> $dest_path"
  else
    local tmp_stage
    tmp_stage="$(mktemp -d "$dest_dir/.tmp.${skill_name}.XXXXXX")"
    if ! cp -R "$src_path"/. "$tmp_stage"/; then
      rm -rf -- "$tmp_stage"
      echo "Error: Failed copying $skill_name into staging directory" >&2
      return 1
    fi
    if [[ -e "$dest_path" || -L "$dest_path" ]]; then
      if ! safe_remove_target "$dest_path" "$skill_name"; then
        rm -rf -- "$tmp_stage"
        return 1
      fi
    fi
    mv -- "$tmp_stage" "$dest_path"
    echo "Installed skill: $skill_name -> $dest_path"
  fi
}

uninstall_skill() {
  local src_path="$1"
  local dest_dir="$2"
  local skill_name
  skill_name="$(basename "$src_path")"
  local dest_path="$dest_dir/$skill_name"

  if [[ ! -e "$dest_path" && ! -L "$dest_path" ]]; then
    echo "[SKIP] Not installed: $dest_path"
    return 0
  fi

  if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] Would uninstall: $dest_path"
    return 0
  fi

  if safe_remove_target "$dest_path" "$skill_name"; then
    echo "Uninstalled skill: $dest_path"
  fi
}

mapfile -t SOURCE_SKILLS < <(collect_source_skills)

for target_dir in "${TARGET_DIRS[@]}"; do
  for skill_path in "${SOURCE_SKILLS[@]}"; do
    if [[ $UNINSTALL_MODE -eq 1 ]]; then
      uninstall_skill "$skill_path" "$target_dir"
    else
      install_skill "$skill_path" "$target_dir"
    fi
  done
done
