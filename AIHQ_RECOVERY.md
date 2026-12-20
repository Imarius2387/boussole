# AI-HQ Recovery — Kairo / Boussole

Status: architecture recovery, no destructive rewrite.

Canonical product name: **Kairo**.

## Reconstructed product intent

Kairo/Boussole is not a generic task manager. It is a personal control plane intended to:
- centralize raw capture, tasks, routines and calendar;
- model short/mid/long-term goals;
- connect goals to projects;
- track intended and actual time allocation;
- use location/context to reconstruct what actually happened;
- integrate health/device signals;
- surface reminders and recommendations;
- link out to external project workspaces (ChatGPT, Claude, GitHub, etc.);
- help the user allocate attention according to their real priorities rather than novelty/impulse.

AI-HQ remains separate: it is the project-development/orchestration engine. Kairo should consume project status and direct time/attention; it should not duplicate each project's full development workspace.

## Current reusable assets

The current repository already contains:
- PWA shell/service worker;
- Kairo, Now, Today, Tasks, Week, Year, Projects, Finance, Foundations, Health, Sleep, Locations views;
- tasks, goals, projects, routines, agenda blocks, health, finance and location state models;
- Supabase synchronization;
- known-location logic and GPS-derived agenda blocks;
- browser notifications;
- existing UX and domain logic.

These assets should be preserved and migrated selectively.

## Architectural failure discovered

Two core requirements are not reliably compatible with the current web/PWA execution model:
1. passive/reliable background location;
2. reliable reminder/notification behavior when the app is not actively running.

The current implementation polls browser geolocation with foreground JavaScript timers and uses browser Notification APIs. This is useful as a fallback, not as the final source of truth for passive tracking.

## Target architecture

### Layer A — Kairo Core
Shared domain model and prioritization logic:
VISION → LIFE DOMAINS → GOALS → PROJECTS → MILESTONES → TASKS/ROUTINES/EVENTS → ACTUAL ACTIVITY/TIME.

### Layer B — Mobile native-capability client
Owns:
- background location/geofencing;
- local/push notifications;
- rapid capture;
- mobile context;
- future health/watch integration.

### Layer C — Web/Desktop dashboard
Owns:
- global one-page command center;
- planning;
- project portfolio;
- objective trees;
- analytics/time allocation;
- configuration and review.

### Layer D — Shared backend
Supabase or successor:
- canonical entities;
- event/time ledger;
- device sync;
- project/link registry;
- recommendations;
- privacy/access rules.

### Layer E — AI-HQ bridge
Kairo stores a compact Project Card / status per external project:
- objective
- priority
- maturity
- next milestone
- dominant blocker
- last activity
- links to ChatGPT/Claude/GitHub
- time spent
- expected next time allocation.

Kairo does not import the entire project context.

## Canonical hierarchy

Life Domain
→ Goal
→ Project / Program
→ Milestone
→ Task / Routine / Event
→ Time Segment / Activity Event

A single Time Segment may carry multiple contextual tags (e.g. family + professional) without duplicating the clock time.

## Priority engine

The priority engine should be deterministic first, AI-assisted second.

Inputs:
- objective rank/weight;
- deadline/commitment;
- impact;
- dependency unlock;
- neglected-goal debt;
- available time;
- energy/context/location fit;
- effort;
- opportunity cost;
- project maturity/Path to Done.

AI explains and challenges the result, but should not be the only source of ranking.

## Decision boards

Use AI-HQ boards only for consequential decisions.
Routine scheduling/prioritization should not invoke a full multi-agent board.

Board triggers:
impact × irreversibility × uncertainty × cross-domain coupling.

## Recovery status

- Canonical product name: Kairo.
- Canonical data model: CREATED.
- Non-destructive v1 → v2 migration strategy: CREATED.
- Migration preview mapper: CREATED + TESTED on synthetic regression cases.
- GitHub Actions model test: PASS.
- Proposed Supabase v2 foundation schema: CREATED, NOT APPLIED.
- Real v1 user-data migration preview: BLOCKED on private export.
- Mobile native-capability choice: NOT YET DECIDED.

## Next architecture gates

1. **HUMAN-ACTION:** provide a current Kairo/Boussole v1 JSON backup/export privately for migration preview.
2. Run the v1 → v2 mapper against the real export and produce a parity/gap report without writing to Supabase.
3. Fix any mapping ambiguity and extend regression tests.
4. Review/complete RLS for all v2 child tables.
5. Only then create v2 Supabase tables in shadow mode.
6. Build project registry + actual-time ledger vertical slice.
7. Choose/test the smallest native mobile strategy for reliable GPS + notifications.
8. Connect AI-HQ Project Cards and work-session tracking.
9. Rebuild the one-page dashboard on the validated model.
10. Add health/watch integrations after core tracking is stable.
