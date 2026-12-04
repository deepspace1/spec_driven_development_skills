#!/usr/bin/env python3
"""Zero-dependency packager for AgentSkills.io & Agensi.io skill distributions."""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

PACK_ARCHIVE_NAME = "spec-driven-dev-skills-pack.zip"
PACK_ROOT_FILES = ("README.md", "LICENSE", "HOW_TO_USE.md")
IGNORED_NAMES = frozenset({
    ".git",
    "__pycache__",
    ".DS_Store",
    "Thumbs.db",
    ".venv",
    "venv",
    "node_modules",
    ".pytest_cache",
})
IGNORED_SUFFIXES = (".pyc", ".pyo", ".pyd")


def should_exclude(path: Path) -> bool:
    """Return True if any path component or suffix should be stripped from archives."""
    for part in path.parts:
        if part in IGNORED_NAMES:
            return True
    return path.suffix.lower() in IGNORED_SUFFIXES


def collect_skill_files(skill_dir: Path) -> list[tuple[Path, Path]]:
    """Return sorted (source_path, archive_rel_path) pairs for a single skill folder."""
    files: list[tuple[Path, Path]] = []
    for item in sorted(skill_dir.rglob("*")):
        if not item.is_file():
            continue
        rel_in_skill = item.relative_to(skill_dir)
        if should_exclude(rel_in_skill):
            continue
        files.append((item, Path(skill_dir.name) / rel_in_skill))
    return files


def collect_pack_files(repo_root: Path, skill_dirs: list[Path]) -> tuple[list[tuple[Path, Path]], list[str]]:
    """Collect root docs and skills/** entries for the Agensi pack archive."""
    entries: list[tuple[Path, Path]] = []
    missing: list[str] = []

    for rel_name in PACK_ROOT_FILES:
        src = repo_root / rel_name
        if src.is_file():
            entries.append((src, Path(rel_name)))
        else:
            missing.append(rel_name)

    for skill_dir in skill_dirs:
        for src, arc_in_skill in collect_skill_files(skill_dir):
            entries.append((src, Path("skills") / arc_in_skill))

    return entries, missing


def write_zip(dest: Path, entries: list[tuple[Path, Path]]) -> int:
    """Write deterministic deflated zip archive and return byte size."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for src, arcname in entries:
            zf.write(src, arcname=arcname.as_posix())
    return dest.stat().st_size


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Package Spec-Driven Development skills for Agensi.io and standalone import."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (default: parent of scripts/)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Output directory (default: <root>/dist)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned archives and file counts without writing files",
    )
    args = parser.parse_args(argv)

    repo_root = args.root.resolve()
    skills_dir = repo_root / "skills"
    if not skills_dir.is_dir():
        print(f"ERROR: skills directory not found at {skills_dir}", file=sys.stderr)
        return 1

    skill_dirs = sorted(
        p for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith(".")
    )
    if not skill_dirs:
        print(f"ERROR: no skill folders found under {skills_dir}", file=sys.stderr)
        return 1

    for skill_dir in skill_dirs:
        if not (skill_dir / "SKILL.md").is_file():
            print(f"ERROR: missing SKILL.md in {skill_dir}", file=sys.stderr)
            return 1

    dist_dir = (args.output_dir or (repo_root / "dist")).resolve()
    per_skill_dir = dist_dir / "skills"

    pack_entries, missing_docs = collect_pack_files(repo_root, skill_dirs)
    if missing_docs:
        print(
            f"ERROR: missing required pack file(s): {', '.join(missing_docs)}",
            file=sys.stderr,
        )
        return 1

    pack_path = dist_dir / PACK_ARCHIVE_NAME
    if args.dry_run:
        print(f"[dry-run] Would write {pack_path} ({len(pack_entries)} files)")
        for skill_dir in skill_dirs:
            skill_entries = collect_skill_files(skill_dir)
            zip_out = per_skill_dir / f"{skill_dir.name}.zip"
            skill_out = per_skill_dir / f"{skill_dir.name}.skill"
            print(f"[dry-run] Would write {zip_out} ({len(skill_entries)} files)")
            print(f"[dry-run] Would write {skill_out} ({len(skill_entries)} files)")
        return 0

    pack_bytes = write_zip(pack_path, pack_entries)
    print(f"Built {pack_path.relative_to(repo_root) if pack_path.is_relative_to(repo_root) else pack_path} ({len(pack_entries)} files, {pack_bytes} bytes)")

    for skill_dir in skill_dirs:
        skill_entries = collect_skill_files(skill_dir)
        for ext in (".zip", ".skill"):
            out_path = per_skill_dir / f"{skill_dir.name}{ext}"
            size = write_zip(out_path, skill_entries)
            label = out_path.relative_to(repo_root) if out_path.is_relative_to(repo_root) else out_path
            print(f"Built {label} ({len(skill_entries)} files, {size} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
