# Athena — Phase 2 Plan

Captured 2026-12-27. Source: `todo.md`'s unscoped "Phase 2" stubs + unresolved `phils_notes.md` entries from 2026-11-16 onward. This file is the working backlog for Phase 2 — update it as items ship instead of re-deriving from notes each time.

## 1. Time Blocks — UX overhaul

Core components, in suggested build order:

1. **Container reordering** — ✅ **staged in dev, uncommitted.** Backend: `reorder_blocks()` in `daemons/blocks.py` + `POST /api/blocks/reorder` in `app.py`. Frontend: `.blk-drag-handle` + a second `Sortable.create` on `#blk-stack` in `templates/index.html` (filters out `.block-col-today` so the Today card can't be dragged). Needs a hands-on test pass + commit before calling it done.
2. **Auto-clear empty blocks on reset** — ✅ **done, uncommitted.** `reset_stale_tasks()` (`daemons/blocks.py`) now deletes any block left with zero own + zero linked tasks after the leftover sweep runs, instead of leaving it for Phil to delete by hand. Returns `blocks_removed` count alongside the existing `moved`/`deleted`/`unlinked`.
3. ~~Daily-total bug~~ — **deleted.** No "daily total" counter exists anywhere in the Block view or day columns in the code — there was nothing to fix. Dropped from scope; raise again with a concrete description of the counter if it resurfaces.
4. **"Today" card → delegation-only** — ✅ **done, uncommitted.** New `makeTodayTaskEl()` in `templates/index.html` replaces `makeTaskEl()` for the Today card only: the checkbox no longer completes a task, it toggles row selection (`.today-selected`). A "send to block" bar (`#today-send-bar`) appears once ≥1 task is selected, with a block picker + Send button that calls `/api/blocks/task/link` for each selected task. Completion is unaffected everywhere else — main grid, Scratchpad, Someday, and a block's own task list (`makeBlockTaskEl`) still use checkbox-as-complete.
5. **View-by filter (Tag / Color / Block)** — ✅ **done, uncommitted.** Phil's design (2026-12-27): Athena has 3 ways to associate a task — **color** (cosmetic, changeable anytime, sometimes auto-applied — see `buildPrefixColorMap`'s ≥2-occurrence hash coloring), **time block** (which block a task sits in), and **tag** (the `"<Name> - "` text-prefix convention, e.g. `"Jezco - ..."` → tag `jezco`). This item makes all 3 filterable. Implemented as a "View by" control — `#wp-view-filter` in the Week/Calendar view (Tag/Color/Block) and `#blk-view-filter` in Block view (Tag/Color only — filtering Block view *by block* is meaningless there, per Phil: "mostly for CAL view"). Picking a dimension + value marks matching tasks (`.view-match`, accent outline) and dims the rest (`.view-dim`, lower opacity) — **never hides anything**, deliberately following the Operations tunnel-vision precedent in this doc (reverted 2026-11-01 for exactly that reason). `getTaskTag()` derives tag from text; color filtering matches the task's explicit `color` field only (not the fuzzy auto-derived prefix color, to keep matching predictable). Selection persists per-view in localStorage. Verified live: tag, color, and block dimensions all correctly mark/dim, block dimension lazy-loads `cachedBlocks` if empty, Clear fully resets.
6. **Block color swatch (color → domain grouping)** — ✅ **done, uncommitted.** New color swatch button in each block's header (next to hide/delete, `.block-color-btn` + popover) sets `time_blocks.color` and cascades it onto every task currently in that block — own tasks (`time_block_tasks`) and linked day/Scratchpad/Someday tasks (`tasks.color`) alike — via new `set_block_color()` in `daemons/blocks.py` + `POST /api/blocks/color`. New blocks auto-get the next color from a fixed sequence (`BLOCK_COLOR_SEQUENCE` — pink first, red last, per Phil) instead of starting colorless. A new "own" task added to a block with no explicit color inherits the block's current color (`add_block_task`), so a block reads as one color at a glance; still editable per-task afterward since color stays cosmetic. Verified live: swatch picker cascades to all linked tasks, new own-task inherits block color correctly.
7. **Entities (auto-block from tag prefix)** — still open, **not** resolved by 5/6 above. Phil's tag concept (prefix → `jezco` etc.) now exists for *filtering*, but typing `"Jezco - "` still doesn't auto-create/assign a dedicated block the way Phil originally asked. Separate follow-up if he wants it; low urgency since tag-based filtering already gets most of the value.

## 2. Operations — 3-part mission + marquee color

New 30-day mission concept: 3 parts, each surfaced as its own distinct mission to keep the 30-day cadence motivating. Example names/colors Phil gave (said we can choose randomly): Operation Mongoose (amber/gold), Operation Orchid (lavender), Operation Snapdragon (teal). Marquee (`#wp-op-marquee`) should render in the active Operation's assigned color instead of one fixed style. Not started.

## 3. Mobile header layout bug

✅ **Staged in dev, uncommitted.** The 7 header buttons (Operations/Recurring/Birthdays/etc.) were overlapping below the 819px breakpoint. Fix: collapsed into a `#header-hamburger-btn` → `.header-menu-items` dropdown (CSS in `static/css/style.css`, wiring in `templates/index.html`'s `toggleHeaderMenu()`). Desktop keeps the plain button row. Needs a mobile pass to confirm before commit.

## 4. Unscoped stubs (from `todo.md`)

No detail attached yet — need scoping conversations before they're buildable:

- **Msg**
- **Msg board**
- **Sound / Shared Codex / Assets** — likely connects to the 2026-08-21 note asking for sound effects on task completion / hide / unhide / owl refocus
- **New features?** — open-ended, no concrete ask yet
- **Prioritize and kill bugs / stale tickets** — a standing triage pass, not a feature

## Status (2026-12-27)

**Regression found + fixed:** §1.1's `#blk-stack` Sortable (container reordering) was configured with `filter: '.block-col-today', preventOnFilter: true` — this correctly kept the Today card from being dragged, but `preventOnFilter: true` also calls `event.preventDefault()` on every mousedown anywhere inside that card, which silently ate clicks into the Today add-task input and §1.4's new block-picker `<select>`. Phil hit this as "can't pick the block when 2 items are selected" and "can't add new tasks to Today." Fixed by changing it to `preventOnFilter: false` (`templates/index.html`) — the card still can't be dragged, but its inputs/select work normally. Verified live via Claude in Chrome: added a task to Today, multi-selected 2 tasks, sent them to Block 1, confirmed they linked, then unlinked them again to leave dev data clean.

Separately found while verifying: the long-running local `flask run` dev process (up ~22h) had no debugger/reloader attached, so it had cached the Jinja template in memory and was serving stale HTML regardless of file edits — `preventOnFilter` was still `true` on disk-matching requests even after the fix was saved. Restarted it with `FLASK_DEBUG=1` so the reloader is active going forward; no more silent-stale-template risk this session.

Done and awaiting a test pass + commit, all uncommitted in the working tree:
- §1.1 container reordering (pre-existing, staged before this session) — plus the `preventOnFilter` regression fix above
- §1.2 auto-clear empty blocks on reset
- §1.4 Today-card delegation-only mode — verified working live (add task, multi-select, send-to-block)
- §1.5 View-by filter (Tag/Color/Block) — verified live in both Week and Block view
- §1.6 Block color swatch + cascade — verified live (cascade to linked tasks, inherit-on-create)
- §3 mobile header hamburger menu (pre-existing, staged before this session)

Dropped: §1.3 daily-total bug (no such counter existed).

Still open:
- §1.7 Entities (auto-block from tag prefix) — separate follow-up, not resolved by 5/6
- §2 Operations 3-part mission + marquee color — not started
- §4 unscoped stubs — scope each before building

**Bug — fixed, committed (`a257bd6`):** text in the View-by filter dropdowns and the Today-card "send to block" dropdown was invisible until hovered. Cause: `.wp-view-filter select` / `.today-send-select` set `background: transparent`, which doesn't carry through to the native `<option>` popup — browsers fall back to a default white popup, so white `--text-primary` text was invisible until the hover highlight gave it contrast. Fixed by giving both the `<select>` and its `<option>`s an explicit solid `background: var(--bg-card)`. Write-up handed to Phil for Quanta's `style.css` too (same risk if any select there ever uses `background: transparent`).

**Sort by (Week view) — done, uncommitted.** New `#wp-sort-select` next to the View-by control: None / Tag / Color / Block. Unlike View-by (which only marks/dims), this one actually reorders the `.wp-task-item` elements on screen within each day column + Scratchpad + Someday — grouped by the chosen dimension, untagged/uncolored/unblocked tasks sorted last, stable within each group. Deliberately **view-only**: it never writes a new `position` to the DB, so switching back to "Sort by…" just calls `loadWeek()` to restore the server's real order instead of needing to remember or persist anything. Selected mode persists in localStorage (`athena-week-sort-by`). Scoped to Week view only, not Block view (Block view's own grouping already covers it). Verified live: sort-by-tag groups tagged tasks correctly with untagged after, switching back to None restores exact original order, color/block modes run without errors and lazy-load `cachedBlocks` when needed.

**Color order reversed (2026-12-27) — done, uncommitted.** Phil: pink is relaxing for morning/early tasks, red fits "whatever's left" at the end — the opposite of the frontend's original `COLOR_MAP` order (red→pink), which made the swatch pickers (card panel, block task, block header) and "Sort by Color" grouping look backwards relative to `BLOCK_COLOR_SEQUENCE` (already pink→red, `daemons/blocks.py`). Reversed `COLOR_MAP`'s declaration order in `templates/index.html` to `pink, purple, blue, teal, green, yellow, orange, red` — same order as `BLOCK_COLOR_SEQUENCE` now. Each color name keeps its original hex value; only the order changed. This also shifts which specific auto-color a given text-prefix tag resolves to in `buildPrefixColorMap` (the hash indexes into `Object.keys(COLOR_MAP)`, so a reordered array changes the result) — cosmetic only, re-verified live that all tasks sharing one prefix (tested with "AM -") still auto-color identically to each other, just possibly a different color than before the reorder. Verified live: swatch pickers and block color popover now show pink first, red last.

**Note on test data:** while verifying §1.4 and §1.5/1.6 live against the real dev DB, some pre-existing placeholder fixtures (tasks literally named "Test Recur Delete" / "test") got temporarily re-linked between blocks during testing. All of *my* test artifacts (new tasks, color changes, block links) were cleaned up and verified back to their prior state. "Test Recur Delete" and "Matt Mackie's birthday today!" being linked to Block 4 is Phil's own doing, unrelated to this session — confirmed 2026-12-27, not a bug.
