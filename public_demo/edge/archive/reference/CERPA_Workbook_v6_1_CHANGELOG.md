# Changelog — CERPA Workbook (Army Org Structure Triples Navigator · EDGE)

All notable changes to the workbook. Format is grouped by release. This release is a
**hardening pass only** — no features added, no workflows changed, no visual redesign.

---

## v6.1 FINAL — Final Ship Fix

**Surgical stabilization patch promoting v6.1 RC → FINAL. No feature drift, no redesign.**

- **Fixed graph state snapshot cloning bug.** `snapshotGraphState()` used `pathNodes.slice()` /
  `pathEdges.slice()`, but those are keyed **objects**, not arrays — `Array.prototype.slice` on an
  object returns `undefined`, silently dropping active path state from undo/rollback snapshots. Both
  are now deep-cloned with `JSON.parse(JSON.stringify(...))`.
- **Hardened undo/rollback graph restoration.** Active path-mode state (node map + edge map) now
  survives undo and seal rollback intact and independent of live state.
- **Completed final operational validation.** Full scenario verified: create path → seal → edit →
  undo → rollback → restore. Confirmed: undo restores triples + audit + meta + seals + graph state;
  seal rollback restores exact history lineage and prior version; graph filtering occurs before
  expansion; CSV / JSON / JSON-LD / TTL exports all function (JSON-LD round-trips 1,475 records
  losslessly); no exceptions, no recursion, no console errors.
- **Version label** updated to **CERPA Workbook v6.1 FINAL**.
- **Release approved for deployment.** This is now operational software, not prototype software.

---

## v6.1 RC — Release Hardening Pass

**Theme:** determinism · trust · rollback integrity · operational safety · clarity
**Posture:** Release Candidate. The operator can experiment without fear of accidental drift.
**Data:** unchanged — SEED_VERSION 6, 1,475 canonical triples, 115 installations.

### Undo improvements
- **Full-state undo.** Undo previously restored triples only. It now snapshots and restores the
  **entire operational state** before every mutation:
  - `triples` (including each triple's per-triple history lineage)
  - `audit` ledger
  - `meta` (version, seal pointer, created, seedVersion, seal log references)
  - `graphState` (selected node, hop depth, inference toggle, predicate filter, tree view, active path)
- Undo is a **true rewind** — the action and its audit entry are undone together ("as if it never happened").
- Stack depth 15, in-memory (session-scoped), bound to the **UNDO (n)** button and **Ctrl/Cmd+Z**
  (ignored while typing in a field).
- Undo now applies uniformly to add, edit, soft-delete, hard-delete, restore, single-triple revert,
  bulk operations, and **seal rollback** (undoing a rollback restores the full pre-rollback universe).

### Rollback improvements
- **Exact seal rollback ("restore entire universe to checkpoint").** Seal snapshots were expanded to
  carry full record metadata **and exact per-triple history lineage**. Rollback now:
  - restores every existing record to its checkpoint value exactly (fields, version, timestamps, history);
  - **recreates** hard-deleted records that existed at the checkpoint, with their original history;
  - **deactivates** (soft-deletes, recoverable) records created after the checkpoint so the active set
    matches the checkpoint exactly;
  - resets the **version pointer** and seal reference to the sealed version.
- **Audit stays append-only.** Rollback does not erase the ledger; it records the rollback as a new
  event. Per-triple history carries the exact checkpoint lineage; the audit ledger carries the
  operational event record. (Deliberate trust choice — the audit trail is never rewritten.)
- Seal log **capped at 4 checkpoints** to bound browser storage now that snapshots carry history.

### Graph corrections
- **Filter before expansion.** The neighborhood BFS previously expanded across all predicates and then
  hid filtered edges (expand-then-hide), leaving orphan nodes. Expansion now **only traverses edges that
  pass the active predicate filter** (filter → expand → render), so the graph is deterministic and
  semantically scoped to the filter.
- Graph exports (DOT / GraphML / Mermaid) and the installation view already honor the predicate filter;
  the in-canvas neighborhood now matches that behavior.

### Architectural hardening
- **Seal snapshot schema** extended with `hist` (per-triple history) alongside the full-metadata fields;
  readers tolerate older snapshots (missing fields default safely), so cached data is not invalidated.
- **Inference memoization.** `computeInferred()` is memoized and invalidated on any persisted change
  (`save()`), and on undo/rollback. The senior-command lookup in rule 3 is indexed by subject
  (removed an O(n²) nested scan).
- **Version locking.** A subtle, non-decorative **"CERPA Workbook v6.1 RC"** marker is fixed to the
  upper-right of the top bar so the operational version is always visible.

### Fixes
- **Recursion / stack-overflow guard.** Commands that are both an installation **owner** (`managedBy`)
  and a **senior command** (`hostsHQ`) — e.g. USAREUR-AF, ARCENT, SMDC — formed a cycle in the
  installation tree. Force-expanding those nodes (via filter or search) recursed infinitely. Added an
  **ancestor-path cycle guard** to the tree renderer; it also hardens search/filter in the
  installation view.

### Operational trust upgrades
- **No silent failures.** `save()` failures now surface via `console.error` **and** a clear toast
  ("SAVE FAILED … export your data; storage may be full"); the working set is kept in memory.
- **Human-readable diagnostics.** Undo and rollback emit `console.warn` on success (what was restored)
  and `console.error` on failure, with the working state left unchanged on a failed restore.
- **Stale-cache safety** retained: a cached dataset from an older schema auto-refreshes on load.
- Debug API extended: `AOTN.undo()`, `AOTN.undoDepth()` (alongside existing `query`, `inferred`,
  `path`, `diff`, `rollbackSeal`, `setPredFilter`, export helpers).

### Verification
- Headless regression suite (jsdom, 27 assertions): **PASS**, exitCode 0.
- Targeted probes: full-state undo (triples + audit + graph state), exact seal rollback (history
  lineage + meta refs + post-checkpoint deactivation), undo-of-rollback, graph filter-before-expand,
  version marker, inference memo stability/invalidation — **all PASS**.

### Notes / non-goals
- No tabs, workflows, layouts, animations, AI gimmicks, or hidden automation were added.
- The interactive workbook is the single-file HTML app; the accompanying **XLSX** is a portable,
  read-only **data export** of the canonical triple set (it cannot host undo/graph/rollback logic).

---

## v6 — Final polish (prior release)
- SEED_VERSION → 6.
- Installation view honors the predicate filter even with an empty search box.
- Graph exports (DOT / GraphML / Mermaid) honor `passesPred`.
- Seal snapshots preserve full triple metadata.
- Baseline history added to all seed-created triples at creation time.
- Added **UNDO LAST ACTION** (initial, triples-only — superseded by full-state undo in v6.1 RC).
