#!/usr/bin/env python3
"""Repaint upstream files into this fork's skin, role for role.

The colour and font maps are *derived*, not configured: both sides of the map
come from ``references/style-guide.md`` -- the old side read out of a git rev
(upstream), the new side out of the working tree. Rows are paired by role name
(``paper``, ``accent``, ``series-1``, ``title``...), which is the same contract
``lint-skin.py`` enforces.

    python3 scripts/reskin.py --from upstream/main skills/diagram-design/assets/example-foo.html
    python3 scripts/reskin.py --from upstream/main --show     # print the map, change nothing
    python3 scripts/reskin.py --selftest

A colour the old skin reused for two roles that the new skin splits (old
``#bfc0c0`` was both ``muted`` dark and ``rule-solid`` light) is ambiguous: it
is reported and left alone, so ``lint-skin.py`` fails on it and a human picks.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE_GUIDE = "skills/diagram-design/references/style-guide.md"

HEX_RE = re.compile(r"(?<![\w-])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")
RGBA_RE = re.compile(r"rgba\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,([^)]+)\)", re.IGNORECASE)
ROW_RE = re.compile(r"^\|(.+)\|\s*$")
HREF_RE = re.compile(r"https://fonts\.googleapis\.com/css2\?[^\"'\s]+")

# Tables keyed by role name. Terminal skin is a separate fixed palette that
# onboarding never touches, so it gets its own map and its own files.
DEFAULT_TABLES = ("### Semantic roles", "### Series palette")
TERMINAL_TABLES = ("### Terminal skin",)
TYPOGRAPHY_TABLE = "## Typography"


def git_show(rev, path):
    return subprocess.run(
        ["git", "show", f"{rev}:{path}"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout


def cell_color(cell):
    """Return the colour a table cell *is*, or None if the cell is prose."""
    value = cell.replace("`", "").strip()
    if HEX_RE.fullmatch(value) or RGBA_RE.fullmatch(value):
        return value
    trimmed = re.sub(r"\s*\([^()]*\)\s*$", "", value)  # "#a65f00 (amber-800)"
    return trimmed if HEX_RE.fullmatch(trimmed) else None


def table_rows(markdown, heading):
    """Yield (role, [values...]) for each body row of the table under *heading*."""
    start = markdown.find(heading)
    if start < 0:
        raise ValueError(f"missing {heading!r} in {STYLE_GUIDE}")
    started = False
    for line in markdown[start + len(heading):].splitlines():
        match = ROW_RE.match(line)
        if not match:
            if started:
                break
            continue
        cells = [cell.strip() for cell in match.group(1).split("|")]
        started = True
        if set("".join(cells)) <= set("-: "):  # separator row
            continue
        role = cells[0].replace("`", "").strip()
        if role.casefold() in {"role", "token"}:  # header row
            continue
        yield role, cells[1:]


def triplet(color):
    if color.startswith("#"):
        value = color.lower()
        if len(value) == 4:
            value = "#" + "".join(char * 2 for char in value[1:])
        return tuple(int(value[offset:offset + 2], 16) for offset in (1, 3, 5))
    return tuple(int(part) for part in RGBA_RE.fullmatch(color).groups()[:3])


def color_map(old_md, new_md, headings, column):
    """old-hex -> new-hex and old-rgb-triplet -> new-rgb-triplet, minus conflicts.

    *column* is 0 for the light column, 1 for dark. Mapping a light file with the
    dark column is what makes ``#bfc0c0`` look ambiguous: it is ``rule-solid``
    light but ``muted`` dark. Tables with a single colour column (terminal skin)
    answer the same either way.
    """
    hexes, triplets, ambiguous = {}, {}, set()

    def record(store, key, value):
        if key in store and store[key] != value:
            ambiguous.add(key)
        store[key] = value

    for heading in headings:
        old_rows = dict(table_rows(old_md, heading))
        for role, new_cells in table_rows(new_md, heading):
            if role not in old_rows:
                continue  # role the fork added; nothing upstream to repaint
            old_colors = [color for color in map(cell_color, old_rows[role]) if color]
            new_colors = [color for color in map(cell_color, new_cells) if color]
            if not old_colors or not new_colors:
                continue
            old = old_colors[min(column, len(old_colors) - 1)]
            new = new_colors[min(column, len(new_colors) - 1)]
            if old.startswith("#") and new.startswith("#"):
                record(hexes, old.lower(), new.lower())
            record(triplets, triplet(old), triplet(new))

    hexes = {key: value for key, value in hexes.items() if key not in ambiguous}
    triplets = {key: value for key, value in triplets.items() if key not in ambiguous}

    # An rgba tint of a colour that maps cleanly as a hex is not really ambiguous:
    # the clash comes from `accent-tint` being declared off a different base hex
    # than `accent`. Fall back to the hex answer -- rgba(accent, alpha) is what
    # the examples actually write.
    for old_hex, new_hex in hexes.items():
        resolved = triplet(old_hex)
        triplets.setdefault(resolved, triplet(new_hex))
        ambiguous.discard(resolved)

    return hexes, triplets, {str(key) for key in ambiguous}


def font_map(old_md, new_md):
    def family(cell):
        cell = re.sub(r"\*[^*]*\*|\([^()]*\)", "", cell.replace("`", ""))
        return cell.strip()

    old_rows = dict(table_rows(old_md, TYPOGRAPHY_TABLE))
    families = {}
    for role, new_cells in table_rows(new_md, TYPOGRAPHY_TABLE):
        if role in old_rows and family(old_rows[role][0]) and family(new_cells[0]):
            families[family(old_rows[role][0])] = family(new_cells[0])

    old_href = HREF_RE.search(old_md)
    new_href = HREF_RE.search(new_md)
    href = (old_href.group(), new_href.group()) if old_href and new_href else None
    return families, href


def reskin(text, hexes, triplets, families, href):
    if href and href[0] != href[1]:
        text = text.replace(href[0], href[1])  # before families: the URL says "Geist" too

    text = HEX_RE.sub(lambda m: hexes.get(m.group().lower(), m.group()), text)

    def swap_rgba(match):
        rgb = tuple(int(match.group(index)) for index in (1, 2, 3))
        if rgb not in triplets:
            return match.group()
        return "rgba({},{},{},{})".format(*triplets[rgb], match.group(4).strip())

    text = RGBA_RE.sub(swap_rgba, text)

    if families:
        # Longest first so "Geist Mono" wins over "Geist"; identity entries stay
        # in the alternation precisely to shield the longer name.
        pattern = "|".join(
            re.escape(name) for name in sorted(families, key=len, reverse=True)
        )
        # "+" is a boundary too, or "Geist" would eat "Geist+Mono" in the font URL.
        text = re.sub(
            rf"(?<![\w+-])({pattern})(?![\w+-])",
            lambda m: families[m.group(1)],
            text,
        )
    return text


def build_maps(rev):
    old_md = git_show(rev, STYLE_GUIDE)
    new_md = (ROOT / STYLE_GUIDE).read_text(encoding="utf-8")
    maps = {
        "light": color_map(old_md, new_md, DEFAULT_TABLES, 0),
        "dark": color_map(old_md, new_md, DEFAULT_TABLES, 1),
        "terminal": color_map(old_md, new_md, TERMINAL_TABLES, 0),
    }
    return maps, font_map(old_md, new_md)


def variant(name):
    # ponytail: filename is the only variant marker the repo carries.
    if "terminal" in name:
        return "terminal"
    return "dark" if "-dark" in name else "light"


def selftest():
    old = """## Typography
| Role | Family | Usage |
|---|---|---|
| `title` | Instrument Serif | H1 |
| `node-name` | Geist (sans) | labels |
| `sublabel` | Geist Mono | ports |

### Font stack
<link href="https://fonts.googleapis.com/css2?family=Geist&display=swap" rel="stylesheet">

### Semantic roles
| Role | Purpose | Default (light) | Default (dark) |
|---|---|---|---|
| `paper` | bg | `#f5f5f5` (white-smoke) | `#2d3142` |
| `ink` | text | `#2d3142` | `#f5f5f5` |
| `muted` | text | `#4f5d75` | `#bfc0c0` |
| `rule-solid` | borders | `#bfc0c0` | `rgba(191,192,192,0.25)` |
| `accent` | focal | `#eb6c36` | `#f08a59` |
| `accent-tint` | fill | `rgba(235,108,54,0.08)` | `rgba(240,138,89,0.10)` |

### Series palette
| Token | Light | Dark | Notes |
|---|---|---|---|
| `series-1` | `#9caf8f` | `#7c8f6f` | ordered |
"""
    new = """## Typography
| Role | Family | Usage |
|---|---|---|
| `title` | Inter | H1 |
| `node-name` | Inter | labels |
| `sublabel` | Geist Mono | ports |

### Font stack
<link href="https://fonts.googleapis.com/css2?family=Inter&display=swap" rel="stylesheet">

### Semantic roles
| Role | Purpose | Default (light) | Default (dark) |
|---|---|---|---|
| `paper` | bg | `#fafafa` | `#0a0a0a` |
| `ink` | text | `#0a0a0a` | `#fafafa` |
| `muted` | text | `#737373` | `#a1a1a1` |
| `rule-solid` | borders | `#e5e5e5` | `#262626` |
| `accent` | focal | `#a65f00` (amber-800) | `#f0b100` |
| `accent-tint` | fill -- brand amber `#fdc700` at low alpha | `rgba(253,199,0,0.22)` | `rgba(240,177,0,0.12)` |

### Series palette
| Token | Light | Dark | Notes |
|---|---|---|---|
| `series-1` | `#ffdf20` | `#ffdf20` | ordered |
"""

    hexes, triplets, ambiguous = color_map(old, new, DEFAULT_TABLES, 0)
    dark_hexes, _dark_triplets, dark_ambiguous = color_map(old, new, DEFAULT_TABLES, 1)
    families, href = font_map(old, new)

    assert hexes["#f5f5f5"] == "#fafafa"
    assert hexes["#eb6c36"] == "#a65f00"
    assert hexes["#9caf8f"] == "#ffdf20"
    assert not ambiguous and not dark_ambiguous, "per-column maps must not collide"
    # #bfc0c0 is rule-solid light but muted dark -- the same colour, two answers.
    assert hexes["#bfc0c0"] == "#e5e5e5" and dark_hexes["#bfc0c0"] == "#a1a1a1"
    assert triplets[(235, 108, 54)] == (166, 95, 0), "rgba(accent, a) follows the accent hex, not the tint base"
    assert families == {"Instrument Serif": "Inter", "Geist": "Inter", "Geist Mono": "Geist Mono"}
    assert variant("example-loop-terminal.html") == "terminal"
    assert variant("example-bar-dark.html") == "dark"
    assert variant("example-bar-full.html") == "light"

    out = reskin(
        "<link href=\"https://fonts.googleapis.com/css2?family=Geist&display=swap\" rel=\"stylesheet\">"
        "--font:'Geist',system-ui; --mono:'Geist Mono'; fill=\"#eb6c36\" "
        "stroke=\"#bfc0c0\" bg:rgba(45,49,66,0.06) h1{font-family:Instrument Serif}",
        hexes, triplets, families, href,
    )
    assert "'Inter',system-ui" in out and "'Geist Mono'" in out, out
    assert "family=Inter&" in out, out
    assert reskin("family=Geist+Mono:wght@400", {}, {}, families, None) == "family=Geist+Mono:wght@400", \
        "'Geist' must not eat 'Geist+Mono' in a font URL"
    assert "#a65f00" in out and "#eb6c36" not in out, out
    assert "#e5e5e5" in out and "#bfc0c0" not in out, "light file takes the light column"
    assert "rgba(10,10,10,0.06)" in out, "alpha must be preserved, RGB remapped"
    assert "font-family:Inter}" in out, out
    print("selftest ok")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--from", dest="rev", default="upstream/main",
                        help="git rev holding the old skin (default: upstream/main)")
    parser.add_argument("--show", action="store_true", help="print the derived map, change nothing")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        selftest()
        return 0

    maps, (families, href) = build_maps(args.rev)
    ambiguous = {name: entry[2] for name, entry in maps.items() if entry[2]}

    if args.show or not args.files:
        for name, (hexes, _triplets, _amb) in maps.items():
            for old, new in sorted(hexes.items()):
                print(f"  [{name}] {old} -> {new}")
        for old, new in sorted(families.items()):
            print(f"  {old!r} -> {new!r}")
        if href and href[0] != href[1]:
            print(f"  font-stack href -> {href[1]}")
        for name, values in ambiguous.items():
            print(f"ambiguous in [{name}], left for lint-skin.py: " + ", ".join(sorted(values)))
        if not args.files and not args.show:
            parser.error("no files given")
        return 0

    changed = 0
    for path in args.files:
        hexes, triplets, _ = maps[variant(path.name)]
        text = path.read_text(encoding="utf-8")
        new_text = reskin(text, hexes, triplets, families, href)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            changed += 1
            print(f"reskinned {path}")
        if href and href[0] != href[1] and "fonts.googleapis.com" in new_text and href[1] not in new_text:
            print(f"  warning: {path} carries a font-stack href that isn't the style-guide one")

    print(f"Summary: {changed}/{len(args.files)} file(s) changed.")
    for name, values in ambiguous.items():
        print(f"ambiguous in [{name}], left for review: " + ", ".join(sorted(values)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
