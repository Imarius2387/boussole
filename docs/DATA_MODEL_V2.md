# Kairo v2 — Canonical Data Model

Status: PROPOSED / implementation-ready foundation  
Goal: create one stable model for goals, projects, tasks, time, context and project links before rebuilding UI.

## Design principles

1. **Intent is not reality.**
   Goals/tasks/calendar describe intended action. Time segments describe observed/confirmed action.

2. **Raw evidence is not canonical truth.**
   GPS, desktop activity, calendar, watch data and AI inference enter as observations. Kairo reconciles them into editable canonical time segments.

3. **Time is stored once.**
   A 2-hour interval remains 2 hours even if it is simultaneously family + professional + one project.

4. **Relations are first-class.**
   Goals may serve several life areas. Projects may serve several goals. A task may belong to a project and support a goal.

5. **AI never becomes the source of truth by itself.**
   Inferred classification stores confidence, provenance and correction state.

6. **Project execution remains external.**
   Kairo stores compact Project Cards and workspace links, not entire ChatGPT/Claude histories.

7. **Migration is non-destructive.**
   The existing v1 JSON state is preserved as a snapshot while v2 runs in shadow/dual-write mode.

---

# A. Intent graph

## life_areas

Hierarchical taxonomy of life areas.

Examples:
- familial
- social
- professionnel
- personnel
  - santé
    - sport
    - alimentation
    - sommeil
    - suivi médical

Fields:
- id
- user_id
- parent_id nullable
- slug
- name
- kind: DOMAIN | SUBDOMAIN | HEALTH_PILLAR | CUSTOM
- weight nullable
- color/icon optional
- active
- sort_order
- created_at / updated_at

Why:
A tree is more flexible than four hard-coded pillars and supports future custom categories.

## goals

Longer-lived outcomes.

Fields:
- id
- user_id
- parent_goal_id nullable
- title
- description
- horizon: SHORT | MID | LONG | DREAM
- status: IDEA | ACTIVE | PAUSED | DONE | DROPPED
- rank / explicit_priority
- target_date nullable
- desired_outcome
- success_criteria
- created_at / updated_at

## goal_area_links

Many-to-many relation because one goal may support several life areas.

Fields:
- goal_id
- area_id
- contribution_weight nullable
- is_primary

## projects

Vehicles used to reach goals.

Fields:
- id
- user_id
- name
- description
- status: IDEA | ACTIVE | BLOCKED | PAUSED | DONE | ARCHIVED
- portfolio_priority
- maturity
- dominant_objective
- intended_weekly_minutes
- last_activity_at
- created_at / updated_at

Examples:
IMA CAPEPS, U-Sport, Kairo, Zimka, e-commerce, musique, Crossfit Ball, Just Meet.

## project_goal_links

Fields:
- project_id
- goal_id
- contribution_weight nullable
- is_primary

## milestones

Fields:
- id
- project_id
- title
- description
- status: TODO | DOING | BLOCKED | DONE | CANCELLED
- sequence
- target_date nullable
- acceptance_criteria
- completed_at nullable

---

# B. Execution layer

## tasks

Concrete actions.

Fields:
- id
- user_id
- title
- description
- status: INBOX | TODO | DOING | WAITING | DONE | CANCELLED
- project_id nullable
- milestone_id nullable
- goal_id nullable
- due_at nullable
- earliest_at nullable
- estimated_minutes nullable
- actual_minutes derived
- urgency
- importance
- energy_requirement nullable
- context_requirements jsonb
- priority_override nullable
- source
- created_at / completed_at / updated_at

## routines

Recurring behaviors.

Fields:
- id
- user_id
- title
- linked_goal_id nullable
- linked_project_id nullable
- area_id nullable
- recurrence_rule
- expected_minutes
- preferred_time_window
- anchor_event nullable
- active
- created_at / updated_at

## calendar_events

Planned time and fixed commitments.

Fields:
- id
- user_id
- title
- start_at
- end_at
- source: MANUAL | CALENDAR_SYNC | ROUTINE | TASK_BLOCK | AI_PLAN
- task_id nullable
- project_id nullable
- goal_id nullable
- location_id nullable
- fixed boolean
- status
- created_at / updated_at

Important:
Calendar events describe **planned** time. They are never automatically treated as actual time.

## captures

Universal inbox.

Fields:
- id
- user_id
- raw_text
- raw_audio_ref nullable
- captured_at
- probable_type
- classification_confidence
- suggested_links jsonb
- status: UNPROCESSED | AUTO_FILED | NEEDS_CLARIFICATION | RESOLVED | DISMISSED
- resolved_entity_type nullable
- resolved_entity_id nullable
- provenance
- created_at / updated_at

Pipeline:
CAPTURE → CLASSIFY → LINK → AUTO-FILE or ONE-TAP CLARIFY.

---

# C. Observed reality

## observations

Immutable/raw evidence from sensors and external systems.

Fields:
- id
- user_id
- source_type:
  MANUAL | GPS | GEOFENCE | CALENDAR | PROJECT_TIMER | DESKTOP_ACTIVITY |
  HEALTH | WATCH | APP_USAGE | IMPORT | AI_INFERENCE
- source_ref nullable
- observed_at
- start_at nullable
- end_at nullable
- payload jsonb
- confidence
- device_id nullable
- created_at

Rule:
Do not overwrite observations to “fix” history. Corrections happen in canonical segments.

## locations

Fields:
- id
- user_id
- name
- latitude
- longitude
- radius_m
- default_area_id nullable
- visit_count
- trusted boolean
- created_at / updated_at

## time_segments

Canonical actual-time ledger.

Fields:
- id
- user_id
- start_at
- end_at
- status: INFERRED | CONFIRMED | CORRECTED | UNKNOWN
- source_summary
- confidence
- primary_area_id nullable
- project_id nullable
- task_id nullable
- goal_id nullable
- location_id nullable
- activity_label
- notes
- created_at / updated_at

Rule:
A time interval exists only once in this table.

## time_segment_area_links

Qualitative/quantitative multi-context classification.

Fields:
- time_segment_id
- area_id
- role: PRIMARY | CONTEXT
- allocation_weight nullable

Analytics:
- qualitative views may show every context tag;
- quantitative time allocation uses either primary_area_id or explicit weights;
- never sum duplicated full duration across every tag.

## time_segment_observation_links

Traceability from canonical segment back to raw evidence.

Fields:
- time_segment_id
- observation_id
- relation: SUPPORTS | CONTRADICTS | GENERATED_FROM

This is critical for explainable correction:
“Why does Kairo think I was at the gym from 18:02–19:23?”

---

# D. Project control bridge

## project_workspaces

External execution surfaces.

Fields:
- id
- project_id
- workspace_type: CHATGPT | CLAUDE | GITHUB | DRIVE | LIVE_APP | OTHER
- label
- url
- role
- is_primary
- created_at / updated_at

## project_states

Latest compact AI-HQ-compatible Project Card.

Fields:
- project_id PK
- dominant_objective
- maturity
- current_milestone_id nullable
- progress_signal
- next_best_action
- blocker
- blocker_owner
- project_status
- source_system
- source_updated_at
- synced_at

## project_events

Small state-change log, not chat history.

Types:
- PROJECT_STATE_UPDATED
- MILESTONE_CHANGED
- BLOCKER_CHANGED
- DECISION
- WORK_STARTED
- WORK_STOPPED
- PROJECT_COMPLETED

Fields:
- id
- project_id
- event_type
- event_at
- source_system
- payload jsonb

---

# E. Recommendations / prioritization

## recommendations

Fields:
- id
- user_id
- recommendation_type
- title
- explanation
- target_entity_type
- target_entity_id nullable
- evidence jsonb
- confidence
- priority
- valid_from
- expires_at nullable
- status: ACTIVE | ACCEPTED | REJECTED | EXPIRED | ACTED
- created_at

Rule:
Recommendations are disposable derived outputs, never canonical truth.

## priority_snapshots

Optional audit of why Kairo ranked something.

Fields:
- id
- user_id
- entity_type
- entity_id
- score
- factor_breakdown jsonb
- calculated_at
- ruleset_version

This makes the prioritization engine explainable and debuggable.

---

# F. Reminders

## reminders

Fields:
- id
- user_id
- target_entity_type
- target_entity_id
- trigger_type: AT_TIME | BEFORE_EVENT | LOCATION_ENTER | LOCATION_EXIT | INACTIVITY | CONDITION
- trigger_config jsonb
- channel: LOCAL_NOTIFICATION | PUSH | IN_APP
- status
- last_triggered_at nullable
- created_at / updated_at

Native mobile execution is required where reliability depends on background operation.

---

# G. Health — separate bounded module

## health_signals

Fields:
- id
- user_id
- source
- metric
- value_numeric nullable
- value_text nullable
- unit nullable
- observed_at
- provenance
- raw_ref nullable
- created_at

Examples:
sleep duration, resting HR, activity duration, manually logged nutrition data.

Rule:
Health/location raw data stays private to Kairo and must never be copied into global AI-HQ learning.

---

# H. Canonical relationships

Life Area ↔ Goal  
Goal ↔ Project  
Project → Milestone  
Goal/Project/Milestone → Task  
Task/Routine → planned Calendar Event  
Sensors/Manual Inputs → Observation  
Observations → canonical Time Segment  
Time Segment ↔ Life Areas  
Project ↔ External Workspaces  
AI-HQ/Claude/ChatGPT → Project State  
Project State + Goals + Time Ledger → Priority Engine → Recommendation

---

# I. What is derived, not stored as truth

Calculate from canonical data:
- actual weekly time per project;
- actual vs intended allocation;
- neglected-goal debt;
- balance percentages;
- project attention drift;
- routine adherence;
- time by life area;
- time by location;
- focus recommendations;
- “what should I do now?” ranking.

Do not store duplicate counters unless needed for caching.

---

# J. Migration boundary

The current v1 object remains available during migration.

V1 → V2 examples:
- pillars → life_areas
- goals → goals + goal_area_links
- projects → projects
- tasks → tasks
- recurring → routines
- standard agenda blocks → calendar_events
- GPS-derived blocks → time_segments + observations
- knownLocations → locations
- food/activity/medical data → health module or preserved legacy snapshot
- project links string → project_workspaces

Migration MUST create a full immutable legacy snapshot first.

---

# K. First implementation slice

Do not implement every table simultaneously.

Slice 1:
1. migration_snapshots
2. life_areas
3. goals + goal_area_links
4. projects + project_goal_links
5. milestones
6. project_workspaces + project_states
7. time_segments + time_segment_area_links

This slice is enough to build:
- goal tree
- project portfolio
- AI-HQ bridge
- actual project time
- intended-vs-actual allocation

Slice 2:
tasks / routines / calendar / captures.

Slice 3:
observations / GPS native ingestion / reconciliation.

Slice 4:
health/watch/reminders/recommendations.

This order minimizes migration risk and creates value early.
