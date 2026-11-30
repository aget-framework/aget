# Corrections since tag — v3.38.0

**What this file is**: the one place where corrections and known defects for v3.38.0 are recorded after the tag. v3.37.0's known defects (`handoffs/CORRECTIONS_v3.37.0.md`, section 2, rows 1, 2 and 4) still apply; their workarounds still work.

**Tag**: v3.38.0 (`f66020113c79fda2de89905bab0c4a65844cc5c9`, peeled commit `95a4eb87d5c43e716a53aa7bca7392ed3ae66c55`) · **Surface opened**: 2026-11-30 · **Rows are append-only**: a row is never edited or removed; when a fix lands, a new row in section 1 names the fix's commit and the row it resolves.

**How to read it**: section 1 holds disclosures and post-tag fixes; section 2 holds known defects that have no fix yet. Each row says what you can do.

## 1. Disclosures and post-tag fixes

| # | Commit | Date | Artifact(s) | What | Why the tag copy is not enough | What you can do |
|---|--------|------|-------------|------|--------------------------------|-----------------|
| 1 | tag `f6602011` (disclosure); entry added on main by the commit that opened this file | 2026-11-30 | `docs/VERSION_HISTORY.md` | The tagged `docs/VERSION_HISTORY.md` has no v3.38.0 entry. The entry, dated 2026-11-30, is added on main after the tag. | The tag and its source archive are frozen, so the omission is permanent there. | Nothing to do for an upgrade: no step reads this file. To read the release record, read `docs/VERSION_HISTORY.md` on main. |

## 2. Known defects, no fix yet

None new in v3.38.0. See `handoffs/CORRECTIONS_v3.37.0.md` section 2 (rows 1, 2 and 4).
