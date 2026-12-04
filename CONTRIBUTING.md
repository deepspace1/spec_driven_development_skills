# Contributing

Contributions that strengthen specification rigor, edge-case coverage, cross-agent compatibility, or documentation clarity are welcome.

## Repository Layout

```text
.
├── skills/                   # Canonical 6 AgentSkills.io skill directories
│   ├── create-agents-md/
│   ├── specify-feature/
│   ├── design-and-tasks/
│   ├── implement-spec/
│   ├── verify-spec/
│   └── evolve-spec/
├── examples/                 # End-to-end worked walkthroughs
├── scripts/
│   ├── validate_skills.py    # Skill frontmatter, link, size, and evals validator
│   └── package_skills.py     # Builds Agensi pack + per-skill .zip/.skill archives
├── .github/workflows/        # CI validation on push and pull requests
├── install.sh                # Local cross-agent installer
├── README.md                 # Overview, workflow, and installation
└── HOW_TO_USE.md             # Copy-paste prompt cheat sheet
```

## Skill Authoring Standards

Every skill under `skills/<skill-name>/` must follow the [AgentSkills.io Specification](https://agentskills.io/specification) and Agensi.io packaging constraints:

1. **Valid YAML Frontmatter Only:**
   - Allowed top-level keys: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.
   - `name` must match the parent directory name (`^[a-z0-9]+(-[a-z0-9]+)*$`, 64 characters or fewer).
   - `description` must be non-empty, 1,024 characters or fewer, written in third person with explicit *"Use when..."* and *"Do NOT use for..."* triggers, and contain **zero `<` or `>` characters**.
2. **Progressive Disclosure & Size Budgets:**
   - Keep `SKILL.md` lean (under 500 lines; aim for 250–300 lines) and place templates or long checklists in `references/`.
   - Keep any helper scripts under `20 KB`.
   - Use **text and code only**—do not add binary images or PDFs inside `skills/` (Agensi delivers skills as text over MCP).
3. **Working Relative Links & Evals:**
   - Verify all relative Markdown links inside `SKILL.md`, `references/`, `README.md`, `HOW_TO_USE.md`, and `examples/` resolve to real files.
   - Include or update `evals/evals.json` when modifying skill triggers or workflow rules.

## Validate Before Opening a PR

Run the zero-dependency validator across all skills:

```bash
python3 scripts/validate_skills.py
```

If you also want to test local installation into a disposable project directory:

```bash
./install.sh --project /tmp/test-sdd-project
```

## Package for Distribution

Build the Agensi.io skill pack archive and standalone per-skill `.zip` / `.skill` bundles into `dist/`:

```bash
python3 scripts/package_skills.py
```

`dist/` is gitignored and should never be committed.
