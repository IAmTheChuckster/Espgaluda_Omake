# build history — [game]

The project's chronological record: **every build, every commit, and the reasoning behind it.**

This file is **append-only**. Never rewrite or reorder past entries — add new ones at the top. The current state of the project lives in [`dev_notes.md`](dev_notes.md); this file answers "what happened, and why."

> **Path convention:** all paths below are repo-relative, written `[repo]\...`. Never substitute a drive letter or absolute machine path. See [Path Conventions](dev_notes.md#path-conventions-repo-relative-paths-only).

## Build 10 — 2026-12-04

Gold is 0x81293A/C, capped at 0x137BF6/0x137C5E. The bonus step 0x81293E/0x812940 indexes a table with ten levels, so it stays capped at 36 (the 1000-gold level) and is re-clamped after the halving routines and the barrier drain. Leaving Kakusei drained one gem per frame (0x125284, while player +0x70 and +0x72 are set); Omake skips it. MAME: gold reached 9999 with step 36; switch-off lost 13 gems in Original and 0 in Omake. Untested: player 2, stage-end gold bonus at high values, MiSTer.

## Build 9 — 2026-12-04

The health bar setup (0x17EB12 / 0x17EAC8) stores a type at +0x14 (word 0x81E044 for the first bar): 0 on main bosses, 1 on mid-bosses. The fan now runs when no bar is up or the type is 1. MAME (stage 1 only): fanned on the type 1 bar, not on the type 0 bar. Later mid-bosses are identified from code only.

## Build 8 — 2026-12-04

User wanted only the two modes on screen. Hook at 0x13CFD4 skips the attract prompt (press start / insert coin) in title state 3; the credit count still draws.

## Build 7 — 2026-12-04

User asked for a mode menu and the title change. Mode flag is the word at 0x81F000 (0x4F52 = Original, anything else = Omake), cleared when the post-coin title starts. Gate stubs at 0x1AEC00 sit in front of the cancel, fan and gem code and replay the original instructions in Original mode. Menu code is called from the post-coin title state (0x13D100); A fakes the Start bit around the game's start check (0x13D486). The title lettering is sprites: the letter table loop at 0x13E7CA now jumps to a new table at 0x1AED96.

MAME check: Original mode ran with 0 calls into the patch code; Omake called all three; Start and A both confirm. Untested: player 2, free play (the menu may not appear), continue and game over flow, MiSTer.

## Build 6 — 2026-12-04

Gem pickup handlers (0x16F7DA +2 gems, 0x16F976 +1) now call code at 0x1AEB80 that adds 10 to the gauge (player +0x24, cap 4000) before the pickup sound at 0x17D72A.

User renamed the MRA to `Espgaluda Omake.mra` and the program ROM to `omake.u38`; patchers follow. 
## Build 5 — 2026-12-04

Code at 0x1AEA00 rewritten: the new bullet plus three copies at angle -12, -4, +4, +12 units (the original is rotated too, so no bullet stays on the aimed line). Each type init is run with the matching coarse angle in d1; the caller's d1 is preserved. Untested: later stages, Kakusei, player 2, slowdown, MiSTer.

## Build 4 — 2026-12-03

Hook at 0x1710DA (shared tail of bullet creation), code at 0x1AEA00: copies the new bullet to a free slot with angle +4 and runs its type init. Skipped while 0x81E030 (health bar) is set. Cancel chain queue raised to 64. Untested: later stages, Kakusei, player 2, slowdown, MiSTer.

## Build 3 — 2026-12-03

Radii raised from 24/10 to 48/24 px because the user found Build 2 cancelled too little. MAME check: 184 kill calls, 119 conversions (50 by chain), none missed against a Lua model. Same untested areas as Build 2.

## Build 2 — 2026-12-03 (not committed separately; included in the Build 3 commit)

Hook at the kill-credit routine 0x178140, new code at 0x1AE88A (zero block, no reads seen in early-stage play). Converts bullets within 24 px using the game's own gold conversion (bullet table 0x818352, handler 0x1700DA) when enemy $23 is 0. A 10 px chain follows, using a 32-position queue on the stack. MAME check: 223 kill calls, 9 conversions (3 by chain), none missed against a Lua model. Untested: Kakusei, later stages, bosses, player 2, MiSTer.

## Build 1 — 2026-12-03 (commit 717aa80, then the arrplus rename)

Replaced the warning screen text and footer. The template's two-file interleave patcher did not fit this single encrypted ROM, so both patchers were rewritten. No passthrough step, by request. Booted in MAME; no in-game play or MiSTer test. Patched program ROM renamed to `arrplus.u38`.

## Why this file exists

This repo is a **template** that gets forked into a new project per game. When that happens, the whole `dev_notes/` directory is copied forward. The new project then needs to answer two different questions, and this split keeps each answer in the right place:

| Question | Answered by |
|----------|-------------|
| "How does this project work right now?" | [`dev_notes.md`](dev_notes.md) — current state, rewritten each build |
| "What has been done to it, and why?" | **this file** — chronological record, appended to each build |

A new project inherits the full engineering record without anyone having to dig through `git log`, guess what a build number means, or re-derive why a design decision was made.

## Relationship to the README

Three files, three audiences — do not duplicate content between them:

| File | Holds | Audience |
|------|-------|----------|
| `README.md` → **Change Notes** | Concise changelog: version, date, one-line summary | Someone browsing the repo on GitHub |
| `dev_notes/build_history.md` (this file) | Full engineering record: commits, files touched, reasoning, gotchas | Someone taking over the project, or you returning months later |
| `dev_notes/dev_notes.md` | Current state: structure, data, paths, workflow, findings | Anyone working on the project today |

The README says *what* changed. This file says *what changed, where, and why*. `dev_notes.md` describes the project as it stands.

## Entry format

Newest entry first, directly below the "Build N" heading:

```
### Build <N> — <YYYY-MM-DD>

**Commits:** `<short-hash>`, `<short-hash>`

**What changed:**
- `<file>` — what changed in it and why

**Why:** the reasoning behind the build

**Gotchas:** things that will cost time to rediscover
```

Rules:

- **One build = one logical commit** where practical. If a build needs several commits, list them all.
- **Commit messages** state *what* changed; these entries state *why*. Complementary, not duplicated.
- **Reference commits by short hash** (e.g. `a1b2c3d`). Use `git show <hash>` for the full diff.
- **Include the gotchas.** An entry that only lists files is nearly as useless as the commit log itself.

---

## Build 0 — Template state (current)

**Commits:** the initial commit of this repository — the template as shipped, with no prior history.

**What it is:** the shipped template. All game-specific values are placeholders. `BUILD = 0`.

| File | Contents |
|------|----------|
| `index.html` | Web patcher — browser-based UI + patching logic. Constants are placeholders (`GAME_NAME`, `ROMSET_NAME`, `PATCHED_ZIP_NAME`, `MRA_NAME`), `BUILD = 0`, `PATCHED`/`OUT_NAMES` empty, `PATCHES` reduced to examples, `MRA_TEMPLATE` empty. |
| `patch.py` | **Empty placeholder** — the CLI patcher and its `--write-web` flag are not implemented yet. `index.html` comments still reference the flag. **Required for Build 1** — must be implemented in `src/` and deployed to repo root, matching `index.html` byte-for-byte. |
| `mister/example.mra` | A real, filled-in MiSTer core definition (CAVE `cv1k`, Build 29). Kept as the **worked example** of a complete core — it does **not** match the placeholder state of `index.html`. Replace it when starting a new project. |
| `roms/` | Holds only an empty `keep` placeholder so the folder survives a clone. **No ROM data is included.** |
| `dev_notes/` | These notes plus [`build_history.md`](build_history.md). |
| `src/` | Empty folder added for patch-making scripts — scripts *you create* when making patches (CLI patcher, helpers, patch generators). **Not** for ROM source files (those stay in `roms/`). **Tracked in git** — committed to GitHub so the patch tooling travels with the project. |

**Why it looks like this:** the template's architecture was distilled from a working CAVE `cv1k` implementation, which proved out the hard parts — program ROM interleaving, EEPROM patching, checksum fill, and MRA embedding. That is why `patch.py` and `index.html` must stay byte-for-byte identical: the Python side is intended to generate the web side's constants (`--write-web`).

**Gotchas:**
- `patch.py` is an **empty placeholder** — the CLI patcher is not implemented. The web patcher in `index.html` is the only working path.
- The `.mra` in `mister/` does **not** match the placeholder state of `index.html`. A new project replaces it.
- No ROM data is included; `roms/` holds only an empty `keep` placeholder.
- `.gitignore` excludes `roms/`, `.claude/`, and `work/`. `roms/keep` is force-tracked so the folder survives a clone.

---

### Reference: what a filled-in game looks like vs the template

The fastest way to see which parts of the template are structural and which are game-specific. The right-hand column is the shipped worked example.

| | Template state (Build 0) | example.mra (worked example) |
|---|---|---|
| Core | *(none — placeholder)* | CAVE `cv1k` |
| Program ROMs | *(empty)* | **16-way interleave** (`<interleave output="16">`) |
| Extra ROM types | *(empty)* | Program (interleaved) + EEPROM + sound + layer 0 + layer 1 + sprites |
| Patches | *(examples only)* | CRC skip, slow-loop skips, EEPROM C-button enable |
| Checksums | *(empty)* | CRC32 + **lane checksums** (`laneSum` helper) and `CHECKSUM_FILL` |
| NVRAM | *(none)* | 526 bytes + high-score RAM init |
| Build | 0 | 29 |

**Transferable lessons:**

- A `.mra` with an `<interleave>` block means the patcher must handle lane ordering — the Python and JS implementations have to agree exactly or the output ZIP differs.
- `FOOTER` and `CHECKSUM_FILL` are game-specific offsets; leaving them at `0x000000` is a valid template state but a real game needs the correct values from the `.mra` and the ROM.
- The `<rom zip="...">` attribute is the single source of truth for the output filename — do not derive it from the MRA filename.
