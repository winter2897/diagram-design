# Style Guide

**The single source of truth for colors, typography, and tokens.** Every diagram draws from this — not from hex values inlined in other reference files. If you want to change the visual skin of Schematic, change this file.

Default skin is a neutral editorial palette — near-white paper, near-black ink, amber accent, grey muted. It's designed to look good out of the box; swap these values (or run [`onboarding.md`](onboarding.md)) and every new diagram inherits the new skin without touching any type-specific logic.

To generate your own from a website URL, see [`onboarding.md`](onboarding.md).

---

## Tokens

### Semantic roles

Every token is referred to by **semantic role**, not by its hex value. Type references (`type-*.md`) and SKILL.md say `accent`, not `#a65f00`.

| Role | Purpose | Default (light) | Default (dark) |
|---|---|---|---|
| `paper` | Page background, default node fill | `#fafafa` | `#0a0a0a` |
| `paper-2` | Diagram container bg, secondary fill | `#f5f5f5` | `#171717` |
| `ink` | Primary text, primary stroke | `#0a0a0a` | `#fafafa` |
| `muted` | Secondary text, default arrow stroke | `#737373` | `#a1a1a1` |
| `soft` | Sublabels, boundary labels | `#a1a1a1` | `#737373` |
| `rule` | Hairline borders | `rgba(10,10,10,0.12)` | `rgba(250,250,250,0.12)` |
| `rule-solid` | Stronger borders, baselines | `#e5e5e5` | `#262626` |
| `accent` | Focal / 1–2 max per diagram | `#a65f00` (amber-800) | `#f0b100` (amber-500) |
| `accent-tint` | Fill for accent-bordered boxes — brand amber `#fdc700` at low alpha | `rgba(253,199,0,0.22)` | `rgba(240,177,0,0.12)` |
| `link` | HTTP/API calls, external arrows | `#2e5aa8` | `#6a95d8` |

> **Brand palette source:** this skin maps a neutral-grey + amber design-token set defined in `oklch`. Source values: `--background oklch(1 0 0)` / `--sidebar oklch(0.985 0 0)` → `paper`, `--foreground oklch(0.145 0 0)` → `ink`, `--muted-foreground oklch(0.556 0 0)` → `muted`, `--ring oklch(0.708 0 0)` → `soft`, `--border oklch(0.922 0 0)` → `rule-solid`, `--chart-4 oklch(0.554 0.135 66.442)` → `accent`, `--primary oklch(0.852 0.199 91.936)` → `accent-tint` base. The hex column is authoritative: the skin linter reads hex from these tables and cannot parse `oklch()`.
>
> Two deliberate deviations from the raw tokens: `paper` uses `--sidebar` (`#fafafa`) rather than pure-white `--background`, so a white-filled `backend` node still lifts off the page; and `accent` uses the darker `--chart-4` rather than `--primary`, because `#fdc700` scores 1.57:1 on white and this skin uses `accent` for 1px strokes and focal text. `--primary` survives as the `accent-tint` fill, where its contrast doesn't have to carry.

> **Note:** The pre-baked example HTML files in `assets/` are re-skinned mechanically (role-for-role) whenever these tokens change; the files listed in `scripts/lint-skin-baseline.txt` predate v2.0 and may still carry off-skin colors the linter skips.

### Inversion rule (light → dark)

Any `rgba(10,10,10, X)` in light becomes `rgba(250,250,250, X)` in dark. Same opacities, RGB flipped. The accent gets a lightness-shift brighter (`#a65f00` → `#f0b100`) to read on dark paper.

### Series palette (multi-series chart types only)

A small set of colors for chart types that genuinely need to distinguish multiple overlapping entities (currently: **radar**). The "1-focal" rule still holds — `accent` is reserved for the focal series; the palette below covers the rest.

| Token | Light | Dark | Notes |
|---|---|---|---|
| `series-1` | `#ffdf20` | `#ffdf20` | Non-focal series — `--chart-1` |
| `series-2` | `#f0b100` | `#f0b100` | Non-focal series — `--chart-2` |
| `series-3` | `#d08700` | `#d08700` | Non-focal series — `--chart-3` |
| `series-4` | `#894b00` | `#894b00` | Non-focal series — `--chart-5` |
| `series-5` | `#733e0a` | `#733e0a` | Non-focal series — `--primary-foreground` |

This is a **single-hue lightness ramp**, not five distinct hues — it reads as an ordered scale. Use it for series that have a natural order (tiers, cohorts, time buckets); for unordered categories with more than three members, prefer a different chart type or split the diagram. The ramp skips `--chart-4` (`#a65f00`) on purpose: that value is `accent`, and a non-focal series wearing the focal color defeats the 1-focal rule.

Fills sit at `0.18` opacity light, `0.22` dark; strokes use the full color. **Don't backfill these tokens to non-chart types** — architecture, swimlane, etc. continue to use muted-ink variants. The series palette is opt-in for diagrams where overlapping shapes demand distinguishable color, not a license to add color elsewhere.

### Terminal skin (opt-in alternate)

A self-contained palette for the terminal-window primitive (see [primitive-terminal.md](primitive-terminal.md)) — a CLI-chrome register for dev-tool posts and technical social cards. It does not replace the default skin above and isn't affected by onboarding; it's a second, fixed skin you opt into per-diagram.

| Token | Hex | Purpose |
|---|---|---|
| `terminal-page` | `#0a0a0a` | Page background behind the window |
| `terminal-paper` | `#141414` | Window body, node fill |
| `terminal-bar` | `#1b1b1b` | Titlebar strip |
| `terminal-border` | `#2b2b2b` | Window border, hairlines |
| `terminal-ink` | `#f5f5f5` | Primary text, primary stroke (the terminal skin keeps its own near-white, one step off default `ink`) |
| `terminal-muted` | `#9a9a9a` | Secondary text, sublabels, ring stroke |
| `terminal-soft` | `#5c5c5c` | Tertiary — inactive dots, spokes |
| `terminal-accent` | `#ff5a36` | The one accent — focal station, prompt sign, active dot |
| `terminal-accent-tint` | `rgba(255,90,54,0.12)` | Fill for accent-bordered boxes |

**1-accent rule still holds.** Everything that isn't `terminal-ink` or `terminal-muted`/`terminal-soft` should be `terminal-accent` — never introduce a second hue.

---

## Typography

**Two families: Inter and Geist Mono.** Inter carries everything a human reads as a name; Geist Mono carries everything the machine owns. There is no third family — the serif display face was dropped, so the page title is Inter at 600.

| Role | Family | Size | Weight | Tracking / case | Usage |
|---|---|---|---|---|---|
| `title` | Inter | 1.75rem | 600 | −0.02em | Page H1 |
| `node-name` | Inter | 12px | 600 | normal | Human-readable labels |
| `sublabel` | Geist Mono | 9px | 400 | normal | Port, protocol, URL, field type |
| `eyebrow` | Geist Mono | 7–8px | 500 | 0.18em, uppercase | Type tags, axis labels |
| `arrow-label` | Geist Mono | 8px | 400 | 0.06em, uppercase | Arrow annotations |
| `callout` | Inter *italic* | 14px | 400 | normal | Editorial asides only |

### Font stack

```html
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,400&family=Geist+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
```

```css
--font:      'Inter', system-ui, sans-serif;
--font-mono: 'Geist Mono', ui-monospace, monospace;
```

**Load-bearing rule:** mono is for *technical* content — ports, commands, URLs, field types, type tags, arrow labels. Names go in Inter. Page title is Inter 600; italic Inter is reserved for annotation callouts (see [primitive-annotation.md](primitive-annotation.md)). The pairing itself is the signal: when a reader sees mono, they know they're looking at a literal string rather than a label someone wrote. At 7–9px that shape difference does work no size ramp can. **Never JetBrains Mono** as a blanket "dev" font, and never a third family.

---

## Stroke, radius, spacing

| Token | Value | Use |
|---|---|---|
| `stroke-thin` | `0.8` | Tag-box outlines, leaf nodes |
| `stroke-default` | `1` | Most strokes |
| `stroke-strong` | `1.2` | Emphasis strokes |
| `radius-sm` | `4` | Small tags |
| `radius-md` | `6` | Node boxes |
| `radius-lg` | `8` | Containers, rings |
| `grid` | `4` | Every coord, size, and gap is divisible by 4 (hard rule) |

---

## Node type → treatment

Semantic role combinations — reference these by name in type specs.

| Type | Fill | Stroke |
|---|---|---|
| `focal` (1–2 max) | `accent-tint` | `accent` |
| `backend` | `#ffffff` (white) | `ink` |
| `store` | `ink @ 0.05` | `muted` |
| `external` | `ink @ 0.03` | `ink @ 0.30` |
| `input` | `muted @ 0.10` | `soft` |
| `optional` | `ink @ 0.02` | `ink @ 0.20` dashed `4,3` |
| `security` | `accent @ 0.05` | `accent @ 0.50` dashed `4,4` |

---

## Customizing the skin

Three options:

1. **Run onboarding** — see [`onboarding.md`](onboarding.md). Drop a URL; the skill extracts the palette + fonts and rewrites this file.
2. **Edit by hand** — change the hex values in the tables above. Run the pre-output taste gate afterward to verify the accent still reads as "focal" against the new paper color.
3. **Brand handoff** — paste your existing design-token JSON into a new section here and map its tokens to the semantic roles above.

### Constraints (don't break these)

- **Contrast**: `ink` must hit WCAG AA on `paper`. `muted` must hit AA on `paper` for 11px+ text.
- **One accent**: pick one color for `accent`. Two accents erases the focal signal.
- **No rainbow palette**: if your brand ships 8 colors, pick 3 (paper, ink, accent). The rest become `muted` variants.
- **Two families**: Inter for names, Geist Mono for technical strings. Not three. If brand typography ships a display face too, map it onto the size/weight ramp instead of adding a family — a third typeface is the fastest way to make a small diagram look busy.
- **Paper is off-white, not pure white**: pure white turns the design sterile and removes the lift a white-filled `backend` node needs. Pick a cream, bone, or light grey one step down from `#ffffff`.
- **Dot pattern is optional, not default**: the 22×22 dot pattern is an opt-in "dotted paper" variant (good for long-form editorial hero diagrams). The default background is a clean `paper` fill, no pattern. When the pattern is enabled, it should sit at ~10% opacity of `ink` on `paper` — visible but quiet.
- **Container is clean by default**: the diagram sits directly on the page paper, no secondary container background or border. A framed variant (`paper-2` bg + `rule` border + 8px radius + padding) is available as an opt-in for card-heavy layouts, but don't reach for it by default — the extra chrome fights the figure.
