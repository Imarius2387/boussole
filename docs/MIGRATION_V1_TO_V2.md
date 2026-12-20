# Kairo v1 → v2 Migration Plan

## Strategy

Use **shadow migration**, not destructive replacement.

Current production truth:
- browser/localStorage state
- Supabase `boussole_data.data` JSON snapshot

Target:
normalized v2 canonical tables.

## Phase M0 — Freeze understanding

Before write changes:
- export current v1 JSON;
- store one immutable migration snapshot;
- record schema version;
- do not change existing UI behavior.

## Phase M1 — Create v2 tables

Create tables alongside `boussole_data`.
No current reads are redirected yet.

## Phase M2 — Backfill

Transform v1 JSON into v2 tables.
Every migrated row stores:
- `legacy_source_id` where useful;
- migration run identifier;
- timestamps.

Unmapped fields remain preserved in the legacy snapshot.

## Phase M3 — Validate parity

Checks:
- same number of active goals;
- same number of projects;
- task/routine counts;
- locations preserved;
- total planned calendar duration by day;
- project links preserved;
- no duplicated actual-time segments.

## Phase M4 — Dual write

New changes continue to update v1 state AND v2 tables temporarily.

Purpose:
prove v2 correctness without breaking the existing app.

## Phase M5 — Read switch by vertical slice

Switch individual features:
1. projects/goals
2. time ledger
3. tasks/calendar
4. location observations
5. health/reminders

Each switch has rollback to v1 JSON.

## Phase M6 — v1 retirement

Only after:
- real-device testing;
- sync tests;
- rollback rehearsal;
- data parity;
- no unresolved P0/P1 migration defect.

Then `boussole_data` becomes archive/fallback rather than primary runtime truth.

## Special mapping rules

### pillars
Convert to hierarchical `life_areas`.
Preserve existing ids where possible as slugs.

### goals
Preserve title, status, horizon, deadline, notes.
Convert pillar/subcat into area links.

### projects
Preserve existing ids where safe.
Parse free-text `links` only if deterministic; otherwise keep as a legacy note pending manual/AI classification.

### blocks
Do not blindly migrate all blocks into one table.
- planned/manual block → `calendar_events`
- GPS-produced actual block → `observations` + `time_segments`
- sleep/lunch legacy special blocks → preserve first, classify in later module

### knownLocations
Convert to `locations`.
Preserve visit count/trust.

### health
Do not force nutrition/medical/sleep into the core migration.
Snapshot first; migrate after the core portfolio/time model is validated.

## Rollback

Every v2 feature switch must allow:
- disabling v2 read;
- restoring v1 state from migration snapshot;
- no deletion of v1 data during pilot.
