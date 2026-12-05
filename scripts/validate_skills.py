#!/usr/bin/env python3
"""validate_skills.py - stdlib-only consistency check for the Motion-DESIGNER skill set.

Checks:
  1. Every .agents/skills/*/SKILL.md opens with YAML frontmatter that has a non-empty
     `name` and `description` (plain, quoted, or block-scalar `>` / `|` values).
  2. Skill names are unique, and each name matches its folder name.
  3. Every skill count stated in AGENTS.md, README.md, INSTALLATION.md, CLAUDE.md and
     video-prompt-enhancer/references/catalog.md equals the real count
     (catalog.md states "sibling" skills: the real count minus video-prompt-enhancer itself).
  4. The plugin manifests in .claude-plugin/ parse as JSON and point at .agents/skills/.
  5. Every projects/*/cues.json validates against .agents/skills/video-director/references/cues.schema.json
     and satisfies basic temporal bounds (0 <= t0 < t1 <= duration).

Usage:  python scripts/validate_skills.py [--root DIR] [--json]
Exit 0 when everything matches, 1 on any mismatch.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Anchored count phrases. Each pattern captures the TOTAL skill count only; subcounts such as
# "Blender 5.2+ Skills (28", "HyperFrames Skills (9", "3 local skills" or "9 upstream packs" never match.
TOTAL_PATTERNS = [
    r"\b[Aa]ll (\d+) (?:workspace |agent |Motion-DESIGNER )?skills\b",
    r"\b(\d+) agent skills\b",
    r"\((\d+) Skills\b",
    r"/ (\d+) (?:agent )?skills\b",
    r"Agent%20Skills-(\d+)",
    r"\bexpect (\d+) SKILL\.md\b",
    r"\b(\d+) canonical agent skills\b",
]
SIBLING_PATTERNS = [r"\b(\d+) [Ss]ibling (?:Motion-DESIGNER )?[Ss]kills\b"]

# file -> (patterns, offset from real count, a count must be stated)
DOCS = {
    "AGENTS.md": (TOTAL_PATTERNS, 0, True),
    "README.md": (TOTAL_PATTERNS, 0, True),
    "INSTALLATION.md": (TOTAL_PATTERNS, 0, True),
    "CLAUDE.md": (TOTAL_PATTERNS, 0, False),
    ".agents/skills/video-prompt-enhancer/references/catalog.md": (SIBLING_PATTERNS, -1, True),
    ".claude-plugin/marketplace.json": (TOTAL_PATTERNS, 0, True),
    ".claude-plugin/plugin.json": (TOTAL_PATTERNS, 0, True),
}


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Minimal YAML frontmatter reader for top-level scalar keys (enough for name/description)."""
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() in ("---", "..."))
    except StopIteration:
        return None
    body, out, i = lines[1:end], {}, 0
    while i < len(body):
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", body[i])
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        i += 1
        if val[:1] in (">", "|"):  # block scalar: gather indented lines
            parts = []
            while i < len(body) and (not body[i].strip() or body[i][:1] in (" ", "\t")):
                parts.append(body[i].strip())
                i += 1
            val = " ".join(p for p in parts if p)
        else:
            # plain multi-line continuation (indented lines after the key)
            while i < len(body) and body[i][:1] in (" ", "\t") and body[i].strip():
                val += " " + body[i].strip()
                i += 1
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
                val = val[1:-1]
        out[key] = val.strip()
    return out


def _is_number(val: object) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def validate_against_schema(val: object, schema: dict, path: str = "$") -> list[str]:
    """Stdlib JSON Schema validator covering the subset used by cues.schema.json."""
    errs: list[str] = []
    if "const" in schema:
        c = schema["const"]
        if type(val) is not type(c) or val != c:
            errs.append(f"{path}: expected const {c!r}, got {val!r}")
            return errs
    if "enum" in schema and val not in schema["enum"]:
        errs.append(f"{path}: value {val!r} not in {schema['enum']!r}")
    t = schema.get("type")
    if t:
        ok_type = (
            (t == "object" and isinstance(val, dict))
            or (t == "array" and isinstance(val, list))
            or (t == "string" and isinstance(val, str))
            or (t == "number" and _is_number(val))
            or (t == "integer" and isinstance(val, int) and not isinstance(val, bool))
            or (t == "boolean" and isinstance(val, bool))
            or (t == "null" and val is None)
        )
        if not ok_type:
            errs.append(f"{path}: expected type '{t}', got {type(val).__name__}")
            return errs
    if _is_number(val):
        if "exclusiveMinimum" in schema and not (val > schema["exclusiveMinimum"]):
            errs.append(f"{path}: expected > {schema['exclusiveMinimum']}, got {val}")
        if "minimum" in schema and not (val >= schema["minimum"]):
            errs.append(f"{path}: expected >= {schema['minimum']}, got {val}")
        if "exclusiveMaximum" in schema and not (val < schema["exclusiveMaximum"]):
            errs.append(f"{path}: expected < {schema['exclusiveMaximum']}, got {val}")
        if "maximum" in schema and not (val <= schema["maximum"]):
            errs.append(f"{path}: expected <= {schema['maximum']}, got {val}")
    if isinstance(val, dict):
        for req in schema.get("required", ()):
            if req not in val:
                errs.append(f"{path}: missing required key '{req}'")
        props = schema.get("properties", {})
        addl = schema.get("additionalProperties", True)
        for k, v in val.items():
            if k in props:
                errs.extend(validate_against_schema(v, props[k], f"{path}.{k}"))
            elif addl is False:
                errs.append(f"{path}: unexpected property '{k}'")
            elif isinstance(addl, dict):
                errs.extend(validate_against_schema(v, addl, f"{path}.{k}"))
    if isinstance(val, list):
        if "minItems" in schema and len(val) < schema["minItems"]:
            errs.append(f"{path}: expected >= {schema['minItems']} items, got {len(val)}")
        if "maxItems" in schema and len(val) > schema["maxItems"]:
            errs.append(f"{path}: expected <= {schema['maxItems']} items, got {len(val)}")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for idx, item in enumerate(val):
                errs.extend(validate_against_schema(item, item_schema, f"{path}[{idx}]"))
    return errs


def validate_cues_semantics(data: dict) -> list[str]:
    """Check temporal consistency of a schema-valid cues.json object."""
    errs: list[str] = []
    dur = data.get("duration")
    if not _is_number(dur):
        return errs
    eps = 1e-6

    def check_span(t0: float, t1: float, label: str) -> None:
        if t0 < -eps or t1 > dur + eps or t1 <= t0:
            errs.append(f"{label}: invalid span [{t0}, {t1}] for duration {dur}")

    hero = data.get("hero")
    if isinstance(hero, dict) and _is_number(hero.get("t0")) and _is_number(hero.get("t1")):
        check_span(hero["t0"], hero["t1"], "$.hero")
        if "poster" in hero and _is_number(hero["poster"]):
            if hero["poster"] < -eps or hero["poster"] > dur + eps:
                errs.append(f"$.hero.poster: {hero['poster']} outside [0, {dur}]")
    for idx, b in enumerate(data.get("beats", ())):
        if isinstance(b, dict) and _is_number(b.get("t0")) and _is_number(b.get("t1")):
            check_span(b["t0"], b["t1"], f"$.beats[{idx}]")
    for field in ("breaths", "holds"):
        for idx, span in enumerate(data.get(field, ())):
            if isinstance(span, list) and len(span) == 2 and _is_number(span[0]) and _is_number(span[1]):
                check_span(span[0], span[1], f"$.{field}[{idx}]")
    for idx, cut in enumerate(data.get("cuts", ())):
        if _is_number(cut) and (cut < -eps or cut > dur + eps):
            errs.append(f"$.cuts[{idx}]: {cut} outside [0, {dur}]")
    for idx, hit in enumerate(data.get("hits", ())):
        if isinstance(hit, dict) and _is_number(hit.get("t")):
            if hit["t"] < -eps or hit["t"] > dur + eps:
                errs.append(f"$.hits[{idx}].t: {hit['t']} outside [0, {dur}]")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = a.root.resolve()

    errors: list[str] = []
    notes: list[str] = []
    skills_dir = root / ".agents/skills"
    files = sorted(skills_dir.glob("*/SKILL.md"))
    real = len(files)
    if not real:
        errors.append(f"no SKILL.md files under {skills_dir}")

    seen: dict[str, str] = {}
    for f in files:
        rel = f.relative_to(root).as_posix()
        fm = parse_frontmatter(f.read_text(encoding="utf-8", errors="replace"))
        if fm is None:
            errors.append(f"{rel}: missing or unterminated YAML frontmatter")
            continue
        name, desc = fm.get("name", ""), fm.get("description", "")
        if not name:
            errors.append(f"{rel}: frontmatter has no `name`")
        if not desc:
            errors.append(f"{rel}: frontmatter has no `description`")
        if not name:
            continue
        if name in seen:
            errors.append(f"{rel}: duplicate name '{name}' (also {seen[name]})")
        seen[name] = rel
        if name != f.parent.name:
            errors.append(f"{rel}: name '{name}' does not match folder '{f.parent.name}'")

    counts: dict[str, list[int]] = {}
    for doc, (patterns, offset, required) in DOCS.items():
        p = root / doc
        if not p.exists():
            errors.append(f"{doc}: file not found")
            continue
        want = real + offset
        hits: list[tuple[int, int]] = []
        for ln, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for pat in patterns:
                hits += [(ln, int(m.group(1))) for m in re.finditer(pat, line)]
        counts[doc] = [n for _, n in hits]
        if not hits:
            (errors if required else notes).append(f"{doc}: no skill count stated" + ("" if required else " (optional)"))
        for ln, n in hits:
            if n != want:
                errors.append(f"{doc}:{ln}: states {n} skills, expected {want}")

    for mf in ("marketplace.json", "plugin.json"):
        p = root / ".claude-plugin" / mf
        if not p.exists():
            notes.append(f".claude-plugin/{mf}: not present")
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f".claude-plugin/{mf}: invalid JSON ({e})")
            continue
        if mf == "plugin.json":
            paths = data.get("skills")
            paths = [paths] if isinstance(paths, str) else (paths or [])
            if not any(Path(root, s).resolve() == skills_dir.resolve() for s in paths):
                errors.append(".claude-plugin/plugin.json: `skills` does not include ./.agents/skills/")

    schema_path = root / ".agents/skills/video-director/references/cues.schema.json"
    cues_checked: list[str] = []
    if not schema_path.exists():
        errors.append(".agents/skills/video-director/references/cues.schema.json: file not found")
    else:
        try:
            cues_schema = json.loads(schema_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f".agents/skills/video-director/references/cues.schema.json: invalid JSON ({e})")
            cues_schema = None
        if cues_schema is not None:
            for cf in sorted((root / "projects").glob("*/cues.json")) if (root / "projects").exists() else []:
                rel = cf.relative_to(root).as_posix()
                cues_checked.append(rel)
                try:
                    cdata = json.loads(cf.read_text(encoding="utf-8"))
                except json.JSONDecodeError as e:
                    errors.append(f"{rel}: invalid JSON ({e})")
                    continue
                serrs = validate_against_schema(cdata, cues_schema)
                if not serrs and isinstance(cdata, dict):
                    serrs.extend(validate_cues_semantics(cdata))
                for se in serrs:
                    errors.append(f"{rel}: {se}")

    report = {"skills": real, "names_unique": len(seen) == real, "counts": counts,
              "cues_checked": cues_checked, "errors": errors, "notes": notes, "ok": not errors}
    if a.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"skills found: {real} (.agents/skills/*/SKILL.md)")
        for doc, ns in counts.items():
            print(f"  {doc}: {', '.join(map(str, ns)) or '-'}")
        print(f"cues.json checked: {len(cues_checked)} ({', '.join(cues_checked) or 'none'})")
        for n in notes:
            print(f"  note: {n}")
        for e in errors:
            print(f"  FAIL: {e}")
        print("OK" if not errors else f"FAILED: {len(errors)} problem(s)")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
