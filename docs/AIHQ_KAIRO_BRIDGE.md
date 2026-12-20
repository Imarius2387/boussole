# AI-HQ ↔ Kairo Bridge Contract

## Goal
Keep Kairo synchronized with projects executed across ChatGPT, Claude, GitHub or other workspaces without copying full conversation histories.

Kairo consumes compact project state, not raw chats.

## Canonical Project Card

Each project has:
- project_id
- name
- domain/archetype
- dominant_objective
- portfolio_priority
- maturity
- current_milestone
- progress_signal
- next_best_action
- blocker
- blocker_owner
- status
- last_activity_at
- intended_weekly_minutes
- actual_weekly_minutes
- links:
  - chatgpt_project
  - claude_project
  - github_repo
  - drive_folder
  - live_product
- updated_by
- updated_at

## Event stream

Kairo also stores lightweight project events:
- WORK_STARTED
- WORK_STOPPED
- MILESTONE_CHANGED
- BLOCKER_CHANGED
- DECISION
- PROJECT_STATE_UPDATED
- PROJECT_COMPLETED

Do not ingest full prompts/responses by default.

## Bridge API / MCP target

A future small bridge service should expose tools such as:
- list_projects()
- get_project(project_id)
- upsert_project_state(project_id, state)
- register_project_links(project_id, links)
- start_work(project_id, task_id?)
- stop_work(project_id)
- log_project_event(project_id, event)
- get_focus_recommendation_context()
- get_time_allocation(period)

## ChatGPT / Claude behavior

At meaningful project state changes:
1. update the project-local canonical state;
2. push the compact Project Card through the bridge when connected;
3. do not push private raw conversations;
4. push only the minimum fields Kairo needs for attention/time orchestration.

## Kairo behavior

Kairo uses Project Cards to:
- rank the portfolio;
- show current milestone/blocker;
- recommend where to spend time;
- launch the correct external workspace;
- measure actual attention vs intended attention;
- detect neglected high-priority projects.

Kairo never becomes the full execution environment for every project.

## Storage

Recommended canonical runtime store:
Supabase tables/API already used by Boussole, extended with:
- projects
- project_workspaces
- project_states
- project_events
- time_segments
- project_goal_links

AI-HQ Drive/GitHub remain authoritative for reusable intelligence and detailed project governance.

## Privacy

The bridge must not store:
- raw private chats by default;
- credentials;
- health/location data in AI-HQ global stores.

Kairo may store personal location/health under the user's private app data, isolated from global AI-HQ learning.
