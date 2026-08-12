---
description: Merge new features from cathrynlavery/diagram-design and repaint them into this fork's skin
---

Pull upstream's changes into this fork without losing the neutral-grey + amber skin.

The split that decides every conflict:

- **Skin sources — keep ours.** `references/style-guide.md`, `scripts/lint-skin.py` (`ALLOWED_FONTS`), `README.md`, `SECURITY.md`, both `plugin.json`, `marketplace.json`, `docs/screenshots/`.
- **Derived files — take theirs, then repaint.** `assets/*.html`, `references/type-*.md`, `references/primitive-*.md`, `SKILL.md`.

`scripts/reskin.py` does the repaint. Its map is derived from the two revisions of `style-guide.md` (role for role, light/dark column by filename), so it needs no configuration.

## Steps

1. Confirm the remote, then fetch and report what is new:

   ```bash
   git remote get-url upstream || git remote add upstream https://github.com/cathrynlavery/diagram-design.git
   git fetch upstream
   git log --oneline main..upstream/main
   ```

   If there is nothing new, say so and stop.

2. Record the merge base — `reskin.py --from` needs the revision whose `style-guide.md` holds *upstream's* skin:

   ```bash
   git merge-base main upstream/main
   ```

3. Branch and merge:

   ```bash
   git switch -c sync/upstream-$(date +%Y%m%d)
   git merge upstream/main
   ```

4. Resolve conflicts by the split above:

   ```bash
   git checkout --ours  -- <skin source>      # style-guide.md, lint-skin.py, README.md, ...
   git checkout --theirs -- <derived file>    # assets/*.html, references/type-*.md, ...
   ```

   Exception: if upstream **added a semantic role, a series token, or a font role**, merge that row into our `style-guide.md` by hand with our own values — `reskin.py` skips roles it cannot find on both sides, and a missing role becomes a lint failure later.

5. Repaint every derived file that came from upstream — new files too, not only conflicted ones:

   ```bash
   python3.14 scripts/reskin.py --from <merge-base> $(git diff --name-only --diff-filter=d HEAD | grep -E '\.(html|md)$')
   ```

   Read its output. Anything reported as `ambiguous` was deliberately left alone: upstream used one colour where our skin uses two, so pick the right role by hand at the lines the linter names in step 7.

6. Regenerate what is generated — never hand-edit these:

   ```bash
   python3.14 scripts/build-icons.py
   ```

7. Verify. All of these must pass before the merge is finished:

   ```bash
   python3.14 scripts/reskin.py --selftest
   python3.14 scripts/lint-skin.py --all --baseline
   python3.14 scripts/test-lint-a11y.py
   python3.14 scripts/verify-sequence-oauth.py
   python3.14 scripts/verify-drawio-import.py
   python3.14 scripts/verify-mermaid-import.py
   git diff --exit-code -- skills/diagram-design/assets/icons.html skills/diagram-design/references/primitive-icons.md
   ```

   `lint-skin.py` is the real proof the skin held: it fails on any colour or font outside our `style-guide.md`. Do not add newly-conflicted files to `scripts/lint-skin-baseline.txt` to make it pass — fix the colour.

8. Report before committing: upstream commits merged, files repainted, ambiguous colours resolved by hand, and anything still open. Do not push without being asked.

## Notes

- Local `python3` is 3.9 and cannot run these scripts — use `python3.14`.
- `docs/screenshots/*.png` are shot against our skin. If upstream changed a diagram's content, the screenshot is stale; flag it rather than silently keeping either version.
- Attribution stays with Cathryn Lavery: `LICENSE`, `marketplace.json` owner, `.codex-plugin/plugin.json` author, and the README About section are never rewritten by this sync.
