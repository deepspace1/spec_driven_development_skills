#!/usr/bin/env python3
"""Zero-dependency validator for AgentSkills.io & Agensi.io skill packs."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote

ALLOWED_TOP_LEVEL_KEYS = frozenset({
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
})
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024
MAX_COMPAT_LEN = 500
MAX_SKILL_LINES = 500
MAX_SCRIPT_BYTES = 20 * 1024

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`+[^`]*`+")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


class ValidationError(Exception):
    """Raised when YAML frontmatter cannot be parsed."""


def _strip_inline_comment(value: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(value):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or value[idx - 1].isspace():
                return value[:idx].rstrip()
    return value.strip()


def _parse_scalar(raw: str) -> Any:
    text = _strip_inline_comment(raw.strip())
    if text == "" or text in ("null", "Null", "NULL", "~"):
        return None
    if text in ("true", "True", "TRUE"):
        return True
    if text in ("false", "False", "FALSE"):
        return False
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        inner = text[1:-1]
        return (
            inner.replace("\\\\", "\\")
            .replace('\\"', '"')
            .replace("\\n", "\n")
            .replace("\\t", "\t")
        )
    if len(text) >= 2 and text[0] == "'" and text[-1] == "'":
        return text[1:-1].replace("''", "'")
    if text.startswith("{") and text.endswith("}"):
        return _parse_flow_mapping(text)
    if text.startswith("[") and text.endswith("]"):
        return _parse_flow_list(text)
    if re.fullmatch(r"-?[0-9]+", text):
        return int(text)
    if re.fullmatch(r"-?[0-9]+\.[0-9]+", text):
        return float(text)
    return text


def _split_top_level(inner: str, sep: str = ",") -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    in_single = False
    in_double = False
    escaped = False
    for ch in inner:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_double:
            buf.append(ch)
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif not in_single and not in_double:
            if ch in "{[":
                depth += 1
            elif ch in "}]":
                depth -= 1
            elif ch == sep and depth == 0:
                part = "".join(buf).strip()
                if part:
                    parts.append(part)
                buf = []
                continue
        buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _parse_flow_mapping(text: str) -> dict[str, Any]:
    inner = text[1:-1].strip()
    if not inner:
        return {}
    result: dict[str, Any] = {}
    for item in _split_top_level(inner):
        if ":" not in item:
            raise ValidationError(f"Invalid flow mapping entry: {item!r}")
        k_raw, v_raw = item.split(":", 1)
        key = str(_parse_scalar(k_raw))
        result[key] = _parse_scalar(v_raw)
    return result


def _parse_flow_list(text: str) -> list[Any]:
    inner = text[1:-1].strip()
    if not inner:
        return []
    return [_parse_scalar(item) for item in _split_top_level(inner)]


def _parse_block_scalar(
    lines: list[str], start_idx: int, style: str, parent_indent: int
) -> tuple[str, int]:
    chomp = ""
    if len(style) > 1 and style[1] in ("-", "+"):
        chomp = style[1]
    fold = style[0] == ">"

    collected: list[str] = []
    block_indent: int | None = None
    idx = start_idx

    while idx < len(lines):
        line = lines[idx]
        if line.strip() == "":
            collected.append("")
            idx += 1
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent <= parent_indent:
            break
        if block_indent is None:
            block_indent = indent
        elif indent < block_indent:
            raise ValidationError(f"Invalid block scalar indentation at frontmatter line {idx + 1}")
        collected.append(line[block_indent:])
        idx += 1

    while collected and collected[-1] == "" and chomp != "+":
        collected.pop()

    if fold:
        paragraphs: list[str] = []
        current: list[str] = []
        for entry in collected:
            if entry == "":
                if current:
                    paragraphs.append(" ".join(current))
                    current = []
                else:
                    paragraphs.append("")
            else:
                current.append(entry)
        if current:
            paragraphs.append(" ".join(current))
        text = "\n".join(paragraphs)
    else:
        text = "\n".join(collected)

    if chomp == "-" or not text:
        return text, idx
    return text + "\n", idx


def _parse_yaml_fallback(raw_yaml: str) -> dict[str, Any]:
    lines = raw_yaml.splitlines()
    data, next_idx = _parse_mapping(lines, 0, min_indent=0)
    if next_idx < len(lines):
        raise ValidationError(f"Unexpected trailing YAML at line {next_idx + 1}")
    return data


def _parse_mapping(
    lines: list[str], start_idx: int, min_indent: int
) -> tuple[dict[str, Any], int]:
    mapping: dict[str, Any] = {}
    idx = start_idx
    expected_indent: int | None = None

    while idx < len(lines):
        raw_line = lines[idx]
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue

        indent = len(raw_line) - len(raw_line.lstrip(" "))
        if indent < min_indent:
            break
        if expected_indent is None:
            expected_indent = indent
        elif indent < expected_indent:
            break
        elif indent > expected_indent:
            raise ValidationError(f"Unexpected indentation in frontmatter line {idx + 1}")

        if stripped.startswith("- "):
            break

        if ":" not in stripped:
            raise ValidationError(f"Expected 'key: value' in frontmatter line {idx + 1}")

        key_part, val_part = stripped.split(":", 1)
        key = str(_parse_scalar(key_part))
        if key in mapping:
            raise ValidationError(f"Duplicate frontmatter key: {key!r}")

        val_stripped = val_part.strip()
        if val_stripped in (">", ">-", ">+", "|", "|-", "|+"):
            scalar_val, idx = _parse_block_scalar(lines, idx + 1, val_stripped, indent)
            mapping[key] = scalar_val
            continue

        if val_stripped == "" or val_stripped.startswith("#"):
            # Nested block (mapping or list) or null
            probe = idx + 1
            while probe < len(lines) and (not lines[probe].strip() or lines[probe].strip().startswith("#")):
                probe += 1
            if probe < len(lines):
                child_indent = len(lines[probe]) - len(lines[probe].lstrip(" "))
                if child_indent > indent:
                    if lines[probe].lstrip(" ").startswith("- "):
                        child_list, idx = _parse_list(lines, probe, child_indent)
                        mapping[key] = child_list
                    else:
                        child_map, idx = _parse_mapping(lines, probe, child_indent)
                        mapping[key] = child_map
                    continue
            mapping[key] = None
            idx += 1
            continue

        mapping[key] = _parse_scalar(val_stripped)
        idx += 1

    return mapping, idx


def _parse_list(lines: list[str], start_idx: int, min_indent: int) -> tuple[list[Any], int]:
    items: list[Any] = []
    idx = start_idx
    while idx < len(lines):
        raw_line = lines[idx]
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        if indent < min_indent or not stripped.startswith("- "):
            break
        items.append(_parse_scalar(stripped[2:]))
        idx += 1
    return items, idx


def parse_frontmatter(skill_md: Path, use_pyyaml: bool = True) -> tuple[dict[str, Any], int]:
    text = skill_md.read_text(encoding="utf-8")
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValidationError("SKILL.md must start with '---' YAML frontmatter delimiter")

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            end_idx = idx
            break
    if end_idx is None:
        raise ValidationError("SKILL.md is missing closing '---' frontmatter delimiter")

    raw_yaml = "\n".join(lines[1:end_idx])
    parsed: Any = None
    if use_pyyaml:
        try:
            import yaml  # type: ignore

            parsed = yaml.safe_load(raw_yaml)
        except ImportError:
            parsed = _parse_yaml_fallback(raw_yaml)
        except Exception as exc:
            raise ValidationError(f"Invalid YAML frontmatter: {exc}") from exc
    else:
        parsed = _parse_yaml_fallback(raw_yaml)

    if not isinstance(parsed, dict):
        raise ValidationError("Frontmatter must be a YAML mapping")

    return parsed, len(lines)


def iter_markdown_links(md_path: Path) -> list[tuple[int, str]]:
    """Extract markdown link destinations outside fenced code blocks and inline code."""
    links: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for lineno, line in enumerate(md_path.read_text(encoding="utf-8").splitlines(), start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            elif marker[0] == fence_char and len(marker) >= fence_len and line.strip() == marker:
                in_fence = False
                continue
        if in_fence:
            continue

        cleaned = INLINE_CODE_RE.sub("", line)
        for match in MD_LINK_RE.finditer(cleaned):
            raw_dest = match.group(1).strip()
            if not raw_dest:
                continue
            if raw_dest.startswith("<") and ">" in raw_dest:
                dest = raw_dest[1:raw_dest.index(">")].strip()
            else:
                dest = raw_dest.split()[0]
            links.append((lineno, dest))
    return links


def validate_skill(
    skill_dir: Path, repo_root: Path, use_pyyaml: bool = True
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append("Missing SKILL.md")
        return errors, warnings

    try:
        fm, line_count = parse_frontmatter(skill_md, use_pyyaml=use_pyyaml)
    except ValidationError as exc:
        errors.append(str(exc))
        return errors, warnings

    if line_count >= MAX_SKILL_LINES:
        errors.append(f"SKILL.md has {line_count} lines (must be < {MAX_SKILL_LINES})")

    unknown_keys = sorted(set(fm.keys()) - ALLOWED_TOP_LEVEL_KEYS)
    if unknown_keys:
        errors.append(f"Disallowed frontmatter keys: {', '.join(unknown_keys)}")

    name = fm.get("name")
    if not isinstance(name, str) or not name:
        errors.append("Missing or non-string 'name' in frontmatter")
    else:
        if len(name) > MAX_NAME_LEN:
            errors.append(f"'name' exceeds {MAX_NAME_LEN} chars ({len(name)})")
        if not NAME_RE.fullmatch(name):
            errors.append(f"'name' {name!r} must match ^[a-z0-9]+(-[a-z0-9]+)*$")
        if name != skill_dir.name:
            errors.append(f"'name' {name!r} does not match folder name {skill_dir.name!r}")

    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("Missing or empty 'description' in frontmatter")
    else:
        if len(desc) > MAX_DESC_LEN:
            errors.append(f"'description' exceeds {MAX_DESC_LEN} chars ({len(desc)})")
        if "<" in desc or ">" in desc:
            errors.append("'description' must not contain '<' or '>' characters")

    if "compatibility" in fm and fm["compatibility"] is not None:
        compat = fm["compatibility"]
        if not isinstance(compat, str):
            errors.append("'compatibility' must be a string")
        elif len(compat) > MAX_COMPAT_LEN:
            errors.append(f"'compatibility' exceeds {MAX_COMPAT_LEN} chars ({len(compat)})")

    if "license" in fm and fm["license"] is not None and not isinstance(fm["license"], str):
        errors.append("'license' must be a string")

    if "allowed-tools" in fm and fm["allowed-tools"] is not None:
        if not isinstance(fm["allowed-tools"], str):
            errors.append("'allowed-tools' must be a space-delimited string")

    if "metadata" in fm and fm["metadata"] is not None:
        meta = fm["metadata"]
        if not isinstance(meta, dict):
            errors.append("'metadata' must be a key-value mapping")
        else:
            for k, v in meta.items():
                if not isinstance(k, str):
                    errors.append(f"metadata key {k!r} must be a string")
                if not isinstance(v, (str, int, float, bool)):
                    errors.append(f"metadata[{k!r}] must be a scalar value")

    # Check script sizes under skill/scripts/
    scripts_dir = skill_dir / "scripts"
    if scripts_dir.is_dir():
        for script_file in sorted(scripts_dir.rglob("*")):
            if script_file.is_file():
                size = script_file.stat().st_size
                if size >= MAX_SCRIPT_BYTES:
                    rel = script_file.relative_to(skill_dir)
                    errors.append(f"{rel} is {size} bytes (must be < {MAX_SCRIPT_BYTES} bytes)")

    # Check all relative markdown links in SKILL.md and references/
    md_files = [skill_md]
    refs_dir = skill_dir / "references"
    if refs_dir.is_dir():
        md_files.extend(sorted(refs_dir.rglob("*.md")))

    resolved_root = repo_root.resolve()
    for md_file in md_files:
        for lineno, dest in iter_markdown_links(md_file):
            if dest.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:")):
                continue
            path_part = unquote(dest.split("#", 1)[0].split("?", 1)[0]).strip()
            if not path_part:
                continue
            target = (md_file.parent / path_part).resolve()
            if not str(target).startswith(str(resolved_root)):
                rel_md = md_file.relative_to(skill_dir)
                errors.append(f"{rel_md}:{lineno} link escapes repository root: {dest}")
                continue
            if not target.exists():
                rel_md = md_file.relative_to(skill_dir)
                errors.append(f"{rel_md}:{lineno} broken relative link: {dest}")

    # Check evals/evals.json if present
    evals_file = skill_dir / "evals" / "evals.json"
    if evals_file.exists():
        try:
            payload = json.loads(evals_file.read_text(encoding="utf-8"))
            if not isinstance(payload, (dict, list)) or len(payload) == 0:
                errors.append("evals/evals.json must be a non-empty JSON object or array")
        except json.JSONDecodeError as exc:
            errors.append(f"evals/evals.json invalid JSON: {exc}")

    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate AgentSkills.io skill folders.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (default: parent of scripts/)",
    )
    parser.add_argument("--skill", help="Validate only a single skill folder name")
    parser.add_argument(
        "--no-pyyaml",
        action="store_true",
        help="Force built-in zero-dependency YAML frontmatter parser",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    args = parser.parse_args(argv)

    repo_root = args.root.resolve()
    skills_dir = repo_root / "skills"
    if not skills_dir.is_dir():
        print(f"ERROR: skills directory not found at {skills_dir}", file=sys.stderr)
        return 1

    # Also verify repo-level scripts stay <20KB
    repo_scripts_dir = repo_root / "scripts"
    failed = False
    if repo_scripts_dir.is_dir():
        for script_file in sorted(repo_scripts_dir.glob("*.py")):
            size = script_file.stat().st_size
            if size >= MAX_SCRIPT_BYTES:
                print(
                    f"FAIL  scripts/{script_file.name}: {size} bytes (must be < {MAX_SCRIPT_BYTES})",
                    file=sys.stderr,
                )
                failed = True

    skill_dirs = sorted(
        p for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith(".")
    )
    if args.skill:
        skill_dirs = [p for p in skill_dirs if p.name == args.skill]
        if not skill_dirs:
            print(f"ERROR: skill '{args.skill}' not found in {skills_dir}", file=sys.stderr)
            return 1

    if not skill_dirs:
        print(f"ERROR: no skill directories found in {skills_dir}", file=sys.stderr)
        return 1

    passed_count = 0
    for skill_dir in skill_dirs:
        errors, warnings = validate_skill(
            skill_dir, repo_root=repo_root, use_pyyaml=not args.no_pyyaml
        )
        if errors:
            failed = True
            print(f"FAIL  skills/{skill_dir.name}")
            for err in errors:
                print(f"      - {err}")
        else:
            passed_count += 1
            print(f"PASS  skills/{skill_dir.name}")
        if args.verbose:
            for warn in warnings:
                print(f"      ! {warn}")

    print(f"\nValidated {len(skill_dirs)} skill(s): {passed_count} passed, {len(skill_dirs) - passed_count} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
