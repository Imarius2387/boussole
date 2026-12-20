# Cairo v2 — Personal Control Plane Architecture

## 1. Product boundary

Cairo answers:
- What matters?
- What should I do now?
- What am I neglecting?
- Where did my time actually go?
- Which project should receive attention next?
- Which life area is under/over-allocated?

AI-HQ answers:
- How should a project itself be developed?
- Which specialist agents/tools/sources should execute the project?
- What is the project's Path to Done?

## 2. Data model

### domains
family / social / personal / professional, extensible.

### goals
parent_goal_id, domain links, horizon, priority, target/outcome, status.

### projects
goal links, external workspace links, portfolio status, milestone, AI-HQ state summary.

### tasks
project/goal links, estimated duration, due/earliest date, recurrence, energy/context requirements, status.

### events
calendar commitments and planned blocks.

### time_segments
start/end, source, confidence, primary activity, optional project/task, location, tags.

### segment_tags
many-to-many contextual classification. Never duplicate duration for overlapping contexts.

### locations
geofence, semantic place, default contexts.

### captures
raw memo/inbox item before classification.

### health_signals
source, metric, timestamp, value, provenance. Keep separate from task/project truth.

### recommendations
generated suggestion, rationale, evidence, expiry, user response.

## 3. Capture pipeline

CAPTURE
→ classify probable type
→ resolve entity links
→ detect ambiguity
→ auto-file if high confidence
→ otherwise one-tap clarification
→ update priority engine.

## 4. Today dashboard

Top row:
- LEFT: today agenda + compact tomorrow preview
- CENTER: capture/memos + recommendations
- RIGHT: actionable todo/routines

Middle row:
- LEFT: goal tree short/mid/long term
- RIGHT: life balance + health pillars

Bottom:
- projects/roadmap portfolio
- expandable hierarchy and external links
- actual vs intended time allocation.

## 5. Time model

Time is the scarce shared resource.

Store actual intervals once.
Allow multiple semantic tags.
For quantitative allocation, use:
- one primary owner OR
- optional explicit weights that sum to 1.

Never double-count a 2-hour interval because it was both family and professional.

## 6. Tracking sources

Possible sources:
- manual
- calendar
- GPS/geofence
- mobile activity
- desktop activity watcher
- health/watch
- project timer
- inferred suggestion

Every inferred event stores confidence and remains correctable.

## 7. Privacy

Location/health are sensitive.
Use least privilege, local processing where possible, explicit retention and reversible deletion.
Do not send raw health/location history to global AI-HQ learning.

## 8. Migration

Preserve current PWA as reference and web surface.
Do not rewrite all logic at once.
Migrate by vertical slices:
1. canonical schema
2. shared API/core
3. project registry + timer
4. native notifications/location
5. one-page dashboard
6. health integrations
7. advanced recommendations.
